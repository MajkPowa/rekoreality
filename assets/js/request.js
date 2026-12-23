(() => {
  "use strict";
  const get = id => document.getElementById("request-" + id);
  const template = document.getElementById("preview-request-template");
  const legacyPreview = (location.origin === "https://majkpowa.github.io" && location.pathname.startsWith("/rekoreality/")) || location.origin === "http://127.0.0.1:4173" || location.origin === "http://localhost:4173";
  // Fail closed on all other origins: contact controls remain in an inert template.
  if (!legacyPreview || !template) return;
  template.replaceWith(template.content.cloneNode(true));
  const form = get("form");
  if (!form) return;
  document.getElementById("public-intake-notice").hidden = true;
  document.getElementById("public-intake-intro").hidden = true;
  document.getElementById("public-intake-privacy").hidden = true;
  document.getElementById("preview-intake-intro").hidden = false;
  document.getElementById("preview-intake-privacy").hidden = false;
  get("return").setAttribute("href", "#request-form");
  document.getElementById("request-process-title").textContent = "Co se stane po odeslání?";

  const steps = [get("house"), get("person")];
  const progress = form.querySelectorAll(".request-progress li");
  const town = get("location");
  const name = get("name");
  const contact = get("contact");
  const consent = get("consent");
  const role = get("role");
  const note = get("note");
  const fields = [town, name, contact, consent];
  const network = get("network");
  const submit = get("submit");
  const label = submit.querySelector("span");
  let sending = false;
  let attempt;

  let step = 0;

  // Copy only predefined choices. Never put contact details in the address.
  const query = new URLSearchParams(location.search);
  const situations = new Map([
    ["inherited", {
      note: "Zvažuji prodej zděděného domu.",
      advice: "Projděte, co v domě zůstane, co si rodina odveze a kolik času budete potřebovat na vyklizení.",
    }],
    ["repairs", {
      note: "Dům potřebuje opravy. Chci vědět, které mají před prodejem smysl.",
      advice: "Rozdělte práce na nutné opravy a úpravy vzhledu. Nechte si každou variantu nacenit zvlášť.",
    }],
    ["time", {
      note: "Na organizaci oprav před prodejem nemám čas.",
      advice: "Ujasněte si nejzazší termín předání a kdo může zajistit přístup řemeslníků do domu.",
    }],
  ]);
  if (query.getAll("role").length === 1 && query.get("role") === "agent") role.value = "agent";
  const situation = situations.get(query.get("situation"));
  if (situation && !note.value) {
    note.value = situation.note;
    get("details").open = true;
  }

  function showStep(index, focus = true) {
    step = index;
    get("result").hidden = true;
    form.hidden = false;
    steps.forEach((fieldset, i) => {
      fieldset.disabled = fieldset.hidden = i !== index;
      if (i === index) progress[i].setAttribute("aria-current", "step");
      else progress[i].removeAttribute("aria-current");
    });
    get("back").hidden = !index;
    network.hidden = true;
    label.textContent = index ? "Odeslat poptávku" : "Pokračovat k telefonu";
    updateSummary();
    if (focus) {
      form.scrollIntoView({ block: "start", behavior: "instant" });
      steps[index].querySelector("input").focus({ preventScroll: true });
    }
  }

  function message(field) {
    const value = field.value.trim();
    if (field === town && !/\p{L}/u.test(value)) return "Napište název obce nebo města. Samotné PSČ nestačí.";
    if (field === name) {
      if (!value) return "Doplňte prosím své jméno.";
      if (!/\p{L}/u.test(value) || !/^[\p{L}\p{M}\s.'’\-]+$/u.test(value)) return "Napište jméno bez čísel a zvláštních symbolů.";
    }
    if (field === contact) {
      const phone = value.replace(/[\s().-]/g, "").replace(/^00/, "+");
      if (!/^(?:\+[1-9]\d{8,14}|[1-9]\d{8})$/.test(phone)) return "Zadejte devítimístné číslo nebo telefon s mezinárodní předvolbou.";
    }
    if (field === consent && !field.checked) return "Potvrďte prosím, že vám můžeme zavolat a poptávku vyřídit.";
    return "";
  }

  function validate(field, editing = false) {
    if (!editing && field !== consent) {
      field.value = field.value.trim().replace(/\s+/g, " ");
    }
    const error = document.getElementById(field.id + "-error");
    error.textContent = message(field);
    error.hidden = !error.textContent;
    field.setAttribute("aria-invalid", !error.hidden);
    return error.hidden;
  }

  function updateSummary() {
    const count = steps[step].querySelectorAll('[aria-invalid="true"]').length;
    get("summary").textContent = !count ? "" : count === 1
      ? "Opravte prosím označený údaj."
      : "Opravte prosím " + count + " označené údaje.";
  }

  form.addEventListener("input", () => {
    network.hidden = true;
    if (step && !sending) label.textContent = "Odeslat poptávku";
  });
  fields.forEach(field => {
    field.addEventListener("input", () => {
      if (field.getAttribute("aria-invalid") === "true") {
        validate(field, true);
        updateSummary();
      }
    });
  });

  function confirmSubmission(reference) {
    get("reference").textContent = reference;
    get("callback").textContent = "Zavoláme vám na číslo končící na " +
      contact.value.replace(/\D/g, "").slice(-3) + ". Probereme stav domu a plánovaný termín prodeje.";
    const advice = {
      agent: "S majitelem si potvrďte cílový termín prodeje, rozsah zastoupení a kdo rozhodne o rozpočtu oprav.",
      family: "Domluvte se v rodině, kdo bude jednat za vlastníky a kdy chcete dům předat.",
      owner: "Ujasněte si termín předání a nejnižší částku, se kterou chcete po prodeji počítat.",
    };
    const sameSituation = situation && note.value === situation.note && role.value !== "agent";
    get("advice").textContent = sameSituation ? situation.advice
      : advice[role.value] || "Ověřte, kdo o prodeji rozhoduje a kdy má být dům připravený k předání.";
    attempt = null;
    form.reset();
    form.hidden = true;
    get("return").hidden = true;
    get("result").hidden = false;
    get("result").scrollIntoView({ block: "start", behavior: "instant" });
    get("result-title").focus({ preventScroll: true });
  }

  function setSending(active) {
    sending = active;
    form.setAttribute("aria-busy", String(active));
    submit.disabled = get("back").disabled = steps[1].disabled = active;
    label.textContent = active ? "Odesíláme…" : "Odeslat poptávku";
  }

  function showError(status) {
    network.textContent = ({
      422: "Zkontrolujte prosím údaje v obou krocích. Poptávku se nepodařilo přijmout.",
      429: "Přišlo příliš mnoho pokusů. Počkejte prosím minutu a zkuste to znovu.",
    })[status] || "Přijetí poptávky se nepodařilo potvrdit. Údaje zůstaly ve formuláři. Zkontrolujte připojení a zkuste to znovu.";
    label.textContent = "Zkusit odeslat znovu";
    network.hidden = false;
    network.focus();
  }

  async function send() {
    network.hidden = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    setSending(true);
    let status;
    let receipt;
    try {
      const data = {
        town: town.value, role: role.value, note: note.value.trim(),
        name: name.value, contact: contact.value, channel: "tel",
        consent: consent.checked, website: get("website").value,
      };
      // A retry after an interrupted response must return the original receipt.
      const snapshot = JSON.stringify(data);
      if (attempt?.snapshot !== snapshot) attempt = { snapshot, id: crypto.randomUUID() };
      const response = await fetch(form.action, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "omit", redirect: "error", referrerPolicy: "no-referrer",
        body: JSON.stringify({ ...data, id: attempt.id }),
        signal: controller.signal,
      });
      status = response.status;
      if (response.ok) {
        const result = await response.json();
        if (result.ok === true && /^RR-[A-F0-9]{12}$/.test(result.reference)) receipt = result.reference;
      }
    } catch {
      // No response means the write may already have succeeded. Keep the retry ID.
    } finally {
      clearTimeout(timeout);
      setSending(false);
    }
    if (receipt) confirmSubmission(receipt);
    else showError(status);
  }

  form.addEventListener("submit", event => {
    event.preventDefault();
    if (sending) return;
    const errors = (step ? fields : [town]).filter(field => !validate(field));
    if (errors.length) {
      if (errors[0] === town && step) showStep(0);
      updateSummary();
      errors[0].focus();
      return;
    }
    if (!step) showStep(1);
    else send();
  });
  get("back").addEventListener("click", () => showStep(0));
  showStep(0, false);
  submit.disabled = false;
})();
