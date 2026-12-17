// Public write-only endpoint. Staff use Cloudflare's authenticated D1 dashboard.
const origins = new Set([
  "https://majkpowa.github.io",
  "http://127.0.0.1:4173",
  "http://localhost:4173",
]);
const roles = new Map([
  ["", "Neuvedeno"], ["owner", "Majitel"], ["family", "Rodina"],
  ["agent", "Makléř"], ["other", "Jiná situace"],
]);
const maxBytes = 8192;
const control = /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u;

function clean(value, max) {
  return typeof value === "string" && value.length <= max && !control.test(value)
    ? value.trim().replace(/\s+/g, " ") : null;
}

function readLead(data) {
  if (!data || data.consent !== true || data.channel !== "tel" || data.website ||
      !roles.has(data.role) || typeof data.id !== "string" ||
      !/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(data.id)) return null;
  const town = clean(data.town, 120);
  const name = clean(data.name, 120);
  const note = clean(data.note, 1000);
  let phone = clean(data.contact, 32)?.replace(/[\s().-]/g, "").replace(/^00/, "+");
  if (!town || !/\p{L}/u.test(town) || !name || !/\p{L}/u.test(name) ||
      !/^[\p{L}\p{M} .'’\-]+$/u.test(name) || note === null ||
      !phone || !/^(?:\+[1-9]\d{8,14}|[1-9]\d{8})$/.test(phone)) return null;
  if (!phone.startsWith("+")) phone = "+420" + phone;
  return { id: data.id, town, name, phone, note, role: roles.get(data.role) };
}

async function save(db, lead) {
  const ref = "RR-" + crypto.randomUUID().replaceAll("-", "").slice(0, 12).toUpperCase();
  // One transaction for a first send and any retries after a lost response.
  // Never reuse a receipt for different contact data.
  const values = [lead.id, lead.town, lead.name, lead.phone, lead.role, lead.note];
  const [, receipt] = await db.batch([
    db.prepare("INSERT INTO poptavky (id, obec, jmeno, telefon, vztah, poznamka, cislo, souhlas_verze) VALUES (?, ?, ?, ?, ?, ?, ?, '2026-12-17') ON CONFLICT(id) DO NOTHING")
      .bind(...values, ref),
    db.prepare("SELECT cislo FROM poptavky WHERE id=? AND obec=? AND jmeno=? AND telefon=? AND vztah=? AND poznamka=?")
      .bind(...values),
  ]);
  if (!receipt.success) throw new Error("Receipt unavailable");
  return receipt.results[0]?.cislo;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin");
    const headers = new Headers({
      "Cache-Control": "no-store",
      "Vary": "Origin",
      "X-Content-Type-Options": "nosniff",
    });
    const error = (status, code) => Response.json({ ok: false, error: code }, { status, headers });
    if (url.pathname !== "/api/poptavky" || url.search) return error(404, "not_found");
    if (!origins.has(origin) && origin !== url.origin) return error(403, "origin");
    headers.set("Access-Control-Allow-Origin", origin);
    if (request.method === "OPTIONS") {
      headers.set("Access-Control-Allow-Methods", "POST, OPTIONS");
      headers.set("Access-Control-Allow-Headers", "Content-Type");
      headers.set("Access-Control-Max-Age", "600");
      return new Response(null, { status: 204, headers });
    }
    if (request.method !== "POST") return error(405, "method");
    if (request.headers.get("Content-Type")?.split(";")[0].trim() !== "application/json" ||
        request.headers.has("Content-Encoding")) return error(415, "media");
    const length = Number(request.headers.get("Content-Length"));
    if (!Number.isInteger(length) || length < 1 || length > maxBytes) return error(413, "size");

    try {
      const rate = await env.SUBMISSIONS.limit({ key: request.headers.get("CF-Connecting-IP") || "local" });
      if (!rate.success) {
        headers.set("Retry-After", "60");
        return error(429, "busy");
      }
      const data = await request.json().catch(() => null);
      const lead = readLead(data);
      if (!lead) return error(422, "invalid");
      const reference = await save(env.DB, lead);
      if (!reference) return error(409, "conflict");
      return Response.json({ ok: true, reference }, { status: 201, headers });
    } catch {
      console.error(JSON.stringify({ event: "lead_storage_unavailable" }));
      return error(503, "unavailable");
    }
  },

  async scheduled(_event, env) {
    // Limit retention in the active inbox. No contact or note is logged.
    await env.DB.prepare("DELETE FROM poptavky WHERE prijato_utc <= datetime('now', '-90 days')").run();
  },
};
