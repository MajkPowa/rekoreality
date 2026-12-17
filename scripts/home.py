"""Owner journey. Model amounts shown without JS match the default calculator."""
from layout import ARROW, chrome, head, callout, photo

# The illustrations use the same black line and a single sun-yellow detail.
BENEFITS = [
    ('''<circle cx="27" cy="14" r="11" fill="var(--sun)" stroke="none"/>
    <path d="M37 18v-3a3 3 0 0 0-3-3H9a4 4 0 0 0-4 4v20a4 4 0 0 0 4 4h26a4 4 0 0 0 4-4v-4M7 12l22-7a2 2 0 0 1 3 2v5"/>
    <path d="M31 21h10v10H31a5 5 0 0 1 0-10Z"/><circle cx="32" cy="26" r="1" fill="currentColor"/>''',
     'Bez plateb předem', 'Schválené opravy financujeme my.'),
    ('''<path d="M9 19v20h24V19L21 8Z" fill="var(--sun)" stroke="none"/>
    <path d="m3 22 18-16 18 16M8 18v21h14m12-21v3M16 39V26h8v4"/>
    <circle cx="35" cy="34" r="10" fill="var(--paper)"/><path d="m30.5 34 3.2 3.3 6-6.3"/>''',
     'Dům zůstává váš', 'O rozsahu oprav i prodeji rozhodujete vy.'),
    ('''<path fill="var(--sun)" stroke="none" d="M29 22h10v18H29z"/>
    <path d="M5 6v34h37M12 32v-6m9 6V21m9 11v-7m9 7V17M11 19l10-8 7 4L40 4m-9 0h9v9"/>''',
     'Odměna jen ze zhodnocení', 'Dělíme se jen o částku navíc po odečtení nákladů.'),
]


def benefits():
    items = ''.join(f'''<li><svg aria-hidden="true" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{icon}</svg>
<div><strong>{title}</strong><p>{text}</p></div></li>''' for icon, title, text in BENEFITS)
    return f'<ul class="home-benefits shell" aria-label="Podmínky spolupráce">{items}</ul>'


def comparison():
    def responsive(state, alt):
        return f'''<picture>
<source media="(min-width: 681px)" srcset="assets/media/panorama-{state}-1280.webp 1280w, assets/media/panorama-{state}.webp 2022w" sizes="(max-width:1493px) 90vw, 1344px">
{photo("dum-" + state, alt, eager=True, sizes="90vw")}
</picture>'''
    return f'''<figure class="compare" aria-label="Ilustrační proměna domu">
{responsive("po", "Vizualizace opraveného domu s dřevěným štítem, terasou a novou střechou")}
<div class="before">{responsive("pred", "Tentýž dům před opravami, s oprýskanou omítkou a původními okny")}</div>
<span class="compare-label left" aria-hidden="true">Před rekonstrukcí</span>
<span class="compare-label right" aria-hidden="true">Po rekonstrukci</span>
<div class="divider" aria-hidden="true"><span><svg width="26" height="24" viewBox="0 0 26 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 7-5 5 5 5m8-10 5 5-5 5"/></svg></span></div>
<input type="range" min="0" max="100" value="50" aria-label="Porovnat dům před a po rekonstrukci" aria-describedby="comparison-about" hidden>
<figcaption id="comparison-about">Vizualizace pomocí AI</figcaption>
</figure>'''


def intro():
    return f'''<section class="home-hero shell">
<div class="hero-copy">
<span class="eyebrow">Rekonstrukce před prodejem</span>
<h1>Prodejte svůj dům <span>za&nbsp;víc.</span></h1>
<p>Rekonstrukci zařídíme a&nbsp;zaplatíme&nbsp;my. Z&nbsp;prodeje se nám vrátí náklady a&nbsp;o&nbsp;zhodnocení domu se podělíme.</p>
<div class="hero-actions">
<a class="btn" href="poptavka.html">Posoudit můj dům {ARROW}</a>
<a class="movie-link" href="assets/media/pribeh.mp4" aria-label="Jak to funguje 0:40 – přehrát video">
<span class="movie-icon"><svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M5 4.25a1.5 1.5 0 0 1 2.25-1.3l10 5.75a1.5 1.5 0 0 1 0 2.6l-10 5.75A1.5 1.5 0 0 1 5 15.75Z"/></svg></span>Jak to funguje <small>0:40</small></a>
</div>

</div>
{comparison()}
</section>
{benefits()}'''


def process():
    steps = [
        ('posouzeni', 'Prohlídka domu s majitelkou a plánem v ruce', 'Spočítáme, co se vyplatí',
         'Porovnáme dnešní hodnotu domu s odhadem po opravách. Ukážeme vám rozpočet i to, co by vám zůstalo při nižší prodejní ceně.'),
        ('remeslo', 'Řemeslník při opravě původní omítky', 'Zajistíme a zaplatíme opravy',
         'Vy schválíte plán a rozpočet. Naši investici zajistí zástavní právo k domu. Potom zařídíme materiál i řemeslníky.'),
        ('interier', 'Světlá kuchyně a obývací pokoj po opravě', 'Vyrovnáme se po prodeji',
         'Nejdřív se vrátí investice a uhradí náklady prodeje. Rozdělíme si jen to, co zbude nad původní hodnotu domu.'),
    ]
    panels = ''.join(f'''<li>
<div class="phase-image">{photo(name, alt, sizes="(max-width: 760px) 90vw, 30vw")}<span>0{i+1}</span></div>
<h3>{title}</h3><p>{copy}</p>
</li>''' for i, (name, alt, title, copy) in enumerate(steps))
    return f'''<section id="postup" class="home-process shell">
<span class="eyebrow">Jak to funguje</span>
<h2>Od prohlídky k prodeji</h2>
<ol>{panels}</ol>
<div class="next-actions"><a class="btn" href="poptavka.html">Posoudit můj dům {ARROW}</a>
<a class="text-link" href="jak-to-funguje.html">Postup a podmínky {ARROW}</a></div>
</section>'''


def model():
    return f'''<section class="home-model" id="rozdeleni-hodnoty">
<div class="shell"><span class="eyebrow">Modelový příklad</span>
<h2>Kolik vám zůstane po prodeji?</h2>
<div class="model-layout"><div class="model-copy">
{photo("klice", "Klíče od domu a dvě staré rodinné fotografie")}
<h3>Dům po rodičích</h3>
<p>Sourozenci zdědili dům v hodnotě <strong>3,8 milionu Kč</strong>. Nechtějí do něj vložit vlastní úspory. REKO zaplatí opravy za 900&nbsp;000&nbsp;Kč a dům jde do prodeje.</p>
<p>Po vrácení investice a odečtení nákladů prodeje se v tomto příkladu dělí částka nad původní hodnotu domu. Majitelé dostanou 60&nbsp;% a&nbsp;REKO 40&nbsp;%.</p>
<div class="model-presets" hidden><button type="button" data-price="4800000">Co když se prodá jen za 4,8 mil.?</button><button type="button" data-price="6000000" hidden>Vrátit původní příklad</button></div>
</div>
<div class="quick-model">
<div class="price-heading"><label for="sale-price">Prodejní cena</label><output id="sale-label" for="sale-price">6 000 000 Kč</output></div>
<input id="sale-price" type="range" min="4000000" max="8000000" value="6000000" step="50000" hidden>
<dl><div><dt>Vrácení investice do oprav</dt><dd>−900 000 Kč</dd></div>
<div><dt>Náklady prodeje (3,7 %)</dt><dd id="sale-costs">−222 000 Kč</dd></div>
<div><dt>Odměna REKO</dt><dd id="sale-share">−431 200 Kč</dd></div></dl>
<div class="model-result" aria-live="polite" aria-atomic="true">Majitelům zůstane<strong id="sale-owner">4 446 800 Kč</strong>
<span id="sale-delta">O 646 800 Kč více než původní hodnota domu.</span></div>
<p>Výsledek není zaručený. Model nepočítá s daněmi ani hypotékou.</p>
<a class="btn" id="full-model" href="kalkulacka.html">Spočítat s vlastními čísly {ARROW}</a>
</div></div></div></section>'''


def faq():
    return f'''<section class="home-faq shell">
<div><span class="eyebrow">Časté dotazy</span><h2>Než se rozhodnete</h2>
</div>
<div>
<details><summary>Musím dům převést na REKO?</summary><p>Vlastníkem zůstáváte vy. Pro zajištění investice se k domu zřizuje zástavní právo. Před podpisem si projdeme, jakou částku kryje, co se stane při nesplacení i jak se zástava vymaže. <a href="pro-majitele.html#zastava">Více o zástavě</a></p></details>
<details><summary>Co když se dům prodá levněji?</summary><p>Pokud po odečtení nákladů nevznikne žádná hodnota navíc, REKO nedostane odměnu. Investice do oprav se ale stále vrací. Může vám proto zůstat méně než původní hodnota domu. Postup při nedostatku peněz je třeba dohodnout ve smlouvě předem.</p></details>
<details><summary>Můžeme zapojit i dům z dědictví?</summary><p>Ano, pokud je jasné, kdo vlastní dům, a všichni vlastníci se na postupu shodnou. <a href="poradna/prodej-zdedeneho-domu.html">Jak se domluvit po dědictví</a></p></details>
<details><summary>Kdy je lepší prodat dům rovnou?</summary><p>Pokud potřebujete peníze rychle, nemůžete se shodnout s ostatními vlastníky nebo pokud očekávané zvýšení ceny nepokryje náklady oprav. <a href="pro-majitele.html#kdy-ne">Kdy opravy vynechat</a></p></details>
</div>
<a class="text-link" href="faq.html">Všechny otázky {ARROW}</a></section>'''


def movie():
    return '''<dialog id="movie" aria-labelledby="movie-heading">
<div class="movie-header"><h2 id="movie-heading">Dům po rodičích</h2><button type="button" aria-label="Zavřít video" autofocus>×</button></div>
<video controls playsinline preload="none" poster="assets/media/klice-768.webp" aria-label="Modelový příběh zděděného domu bez zvuku">
<source src="assets/media/pribeh.mp4?v=2" type="video/mp4"></video>
<details><summary>Text příběhu a výpočet</summary>
<p>Sourozenci chtějí prodat dům po rodičích. Původní odhad je 3 800 000 Kč. Sourozenci schválí rozpočet a REKO zajistí a předem zaplatí opravy za 900 000 Kč. Dům zůstává sourozencům, investici zajišťuje zástavní právo.</p>
<p>Při prodeji za 6 000 000 Kč se vrátí investice a odečtou náklady prodeje 222 000 Kč. Zbývá 1 078 000 Kč nad původní hodnotu. Z toho připadá 60 % sourozencům a 40 % REKO jako odměna.</p>
<p>Sourozencům tedy v modelu zůstane celkem 4 446 800 Kč před daněmi a hypotékou. Při prodeji za 4 800 000 Kč by i bez odměny REKO dostali 3 722 400 Kč, o 77 600 Kč méně než původní odhad.</p></details>
<a href="#rozdeleni-hodnoty" class="btn">Vyzkoušet jinou cenu</a></dialog>'''


def build_home(cards):
    header, footer = chrome()
    meta = head('Rekonstrukce domu před prodejem', 'Opravy zařídíme a zaplatíme předem. Zjistěte, jak se po prodeji vrací investice a kolik vám může zůstat po odečtení nákladů.', 'index.html',
                styles=['estate','home'], scripts=['model','home'])
    return f'''{meta}<body>
<a class="skip-link" href="#main-content">Přejít k obsahu</a>
{header}
<main id="main-content">
{intro()}
{process()}
{model()}
<section id="nabidka" class="home-work shell">
<div class="work-title"><span class="eyebrow">Naše realizace</span><h2>Podívejte se dovnitř</h2></div>
<div class="estate-grid">{cards}</div>
<a class="btn outline" href="nemovitosti.html">Všechny realizace {ARROW}</a>
</section>
{faq()}
{callout()}
{movie()}
</main>
{footer}
</body></html>
'''
