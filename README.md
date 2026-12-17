# RekoReality

Český web pro majitele starších domů, kteří zvažují rekonstrukci před prodejem. Obsahuje i samostatnou cestu pro makléře, galerii realizací a poradnu. V repozitáři je 17 hotových stránek. Web běží na [GitHub Pages](https://majkpowa.github.io/rekoreality/). [Poptávky](https://majkpowa.github.io/rekoreality/poptavka.html) přijímá samostatná serverová část v Cloudflare Workers.

[Náhled na počítači](output/redesign-2026-12-17/desktop.jpg) · [Náhled na mobilu](output/redesign-2026-12-17/mobil.jpg) · [Celá úvodní stránka](output/redesign-2026-12-17/uvod.jpg) · [Průzkum publika a šesti služeb](docs/pruzkum.md) · [Rozbor sedmi referencí z Refero](docs/design.md)

## Lokální spuštění

```powershell
python -m http.server 4173 --bind 127.0.0.1
```

Otevřete [lokální náhled](http://127.0.0.1:4173/). Obrázky, písmo DM Sans, video a všechny skripty se načítají ze stejného webu. **Ruční odeslání i z lokálního náhledu na portu 4173 ukládá skutečnou poptávku.** Pro ověření bez odesílání použijte automatické testy níže.

## Cesty návštěvníků

- Na [úvodu](index.html) lze porovnat stav domu před opravou a po ní, pustit si 40sekundový modelový příběh nebo rovnou začít žádost. Srovnání lze ovládat dotykem i klávesnicí. Video má pod přehrávačem textovou verzi.
- Tři kroky ukazují, kdo schvaluje rozpočet, hradí práce a rozhoduje o prodeji. Podrobnosti jsou v [postupu](jak-to-funguje.html), na stránkách [pro majitele](pro-majitele.html) a [pro makléře](pro-maklere.html) i v [častých otázkách](faq.html).
- Model na úvodu předá zvolenou cenu přes parametr `cena` do [kalkulačky](kalkulacka.html). Návštěvník si může upravit hodnotu domu, opravy i prodejní náklady. Výpočet je přístupný bez zadání kontaktu.
- [Žádost](poptavka.html) začíná obcí. Ve druhém kroku se doplňuje jméno, telefon a souhlas s kontaktováním. Odkaz s `?role=agent` předvolí makléře. Po uložení se zobrazí číslo poptávky, poslední tři číslice telefonu a postup od zpětného hovoru k případné prohlídce.
- [Realizace](nemovitosti.html) mají filtr, dva detaily s galeriemi a přímé odkazy na původní inzeráty. Poptávka kupujícího směřuje k inzerentovi. [Poradna](poradna/index.html) obsahuje šest článků k rozhodování před prodejem a odkazy na zdroje.

## Příjem poptávek

Oprávněný uživatel Cloudflare otevře v D1 databázi `rekoreality-poptavky`, zvolí Studio a tabulku `poptavky`. Nejnovější záznamy jsou nahoře při seřazení podle `prijato_utc` sestupně. Každý začíná stavem „Nová“. Po zavolání lze stav v tabulce upravit. **Příchozí poptávky kontrolujte pravidelně. E-mailová upozornění nejsou zapnutá.**

[Server](server/index.js) přijímá pouze JSON na `POST /api/poptavky`. Ověří původ, velikost, povinná pole, telefon a souhlas, omezuje četnost pokusů a hlídá skryté pole proti automatům. Telefon bez předvolby ukládá s +420. Čtení ani výpis záznamů nemá veřejnou adresu. Skript neukládá osobní údaje do URL ani do úložiště prohlížeče. Neposílejte obsah tabulky do veřejného repozitáře.

Potvrzení se zobrazí po úspěšné transakci. Při ztrátě spojení lze stejný formulář znovu odeslat se stejným identifikátorem. Denní úloha odstraňuje z aktivní tabulky záznamy po 90 dnech od přijetí. Změny této lhůty a účelu zpracování promítněte i do [informací u formuláře](poptavka.html#soukromi).

Na webu je uvedena značka REKO Reality. Úplnou identifikaci provozovatele, přímý kontakt, smluvní a reklamační podmínky je třeba doplnit z ověřených podkladů. Právní, účetní a daňové nastavení zamýšlené služby včetně zástavy a DPH vyžaduje samostatné posouzení.

### Nasazení serverové části

Na vývojovém počítači je lokální konfigurace `server/wrangler.json`. Při práci z nové kopie ji vytvořte ze `server/wrangler.example.json` a vložte identifikátor existující D1 databáze ze správy Cloudflare. Použijte přihlášený účet provozovatele a Node.js 22.19 nebo novější. Před nasazením ověřte název služby a cílovou databázi. Po změně domény upravte také seznam povolených zdrojů a cílovou adresu formuláře.

```powershell
npx --yes wrangler@4.175.0 d1 migrations apply DB --local --config server/wrangler.json
npx --yes wrangler@4.175.0 dev --local --config server/wrangler.json --ip 127.0.0.1 --port 8793
# V dalším terminálu
python dev/check_poptavky.py
npx --yes wrangler@4.175.0 deploy --dry-run --config server/wrangler.json
npx --yes wrangler@4.175.0 d1 migrations apply DB --remote --config server/wrangler.json
npx --yes wrangler@4.175.0 deploy --config server/wrangler.json
```

### Výpočet

Společná funkce [assets/js/model.js](assets/js/model.js) odečte od prodejní ceny původní hodnotu domu, investici a náklady prodeje. Odměna REKO v modelu odpovídá 40 % z kladného rozdílu. Při nulovém nebo záporném rozdílu je odměna nulová a náklady na opravy se stále vracejí. Majiteli zbývá prodejní cena po odečtení investice, nákladů prodeje a odměny. Výsledek může být nižší než výchozí hodnota. Výpočet nezahrnuje daně, hypotéku ani další individuální náklady.

Poměr 60 ku 40 a čísla z příběhu jsou příklady. Při jejich změně upravte také pevné částky v šabloně, kalkulačce, videu, přepisu, testech a příslušných textech. Skutečné výsledky realizací lze zveřejnit po doložení nákladů a prodejních cen.

### Fotografie a video

[Nové ilustrace a jejich zadání](assets/media/README.md) doprovázejí modelové situace. Podklady pro lokální sestavení [videa](assets/media/pribeh.mp4) jsou v [dev/pribeh.py](dev/pribeh.py). Příkaz `python dev/pribeh.py --preview` připraví ukázkové snímky. Bez volby `--preview` přepíše výsledné video. Je potřeba Playwright pro Python, Chromium a FFmpeg.

Fotografie skutečných nemovitostí v Hlinsku a Karlštejně pocházejí z dodaných inzerátů. [Původ fotografií](assets/img/properties/CREDITS.md) a [data nemovitostí](content/properties.json) zachovávají jejich zdroje. Nabídkové ceny odpovídají údajům z 6. října 2026. Aktuální cenu a dostupnost je potřeba ověřit u inzerenta. Při aktualizaci změňte v datech i `verifiedAt`. Datum u cen se generuje z tohoto pole.

## Úpravy webu

| Co upravit | Zdroj |
|---|---|
| Navigace, patička, logo, metadata a cesty k souborům | `scripts/layout.py` a `assets/img/favicon.svg` |
| Úvod, porovnání, video a krátký propočet | `scripts/home.py`, `assets/css/home.css` a `assets/js/home.js` |
| Katalog a detaily | `content/properties.json`, `scripts/build_site.py` a soubory `estate.css`, `estate.js` |
| Obsah šesti stránek služby | Prvek `main` přímo v HTML. Hlavičku a patičku obnovuje `scripts/services.py`. |
| Poradna a sitemap | `content/articles/*.json` a `scripts/build_articles.py` |
| Společné styly a mobilní menu | `assets/css/site.css`, `assets/fonts/` a `assets/js/main.js` |

Po úpravě zdrojů spusťte z kořene repozitáře následující příkaz a uložte i nově vygenerované soubory.

```powershell
python scripts/build_site.py --all
```

Stačí standardní knihovna Pythonu. Stránky služby upravujte uvnitř `<main id="main-content">`. U článků při podstatné aktualizaci přidejte `dateModified` ve formátu `YYYY-MM-DD` a zachovejte `datePublished`.

## Ověření

S běžícím lokálním serverem lze spustit kontroly navigace, odkazů, obrázků, strukturovaných dat, typografie a interakcí. Testy webu nahrazují odpověď serveru a blokují odesílání do skutečné databáze. Výchozí test potřebuje nainstalovaný Chrome a balíček Playwright. Pro kontrolu přístupnosti použijte i volitelný balíček axe-core.

```powershell
python -m pip install playwright
npm.cmd install --prefix tmp/redesign axe-core
python dev/check_site.py --axe tmp/redesign/node_modules/axe-core/axe.min.js
python -m playwright install firefox webkit
python dev/check_site.py --engine firefox --flows-only
python dev/check_site.py --engine webkit --flows-only
```

Automatické testy nenahrazují vyzkoušení s majiteli domů. [Plán ověření](docs/pruzkum.md) rozlišuje vyplnění žádosti od případu, který se skutečně hodí k rekonstrukci.

## Publikace a indexace

Stávající [GitHub Pages](https://majkpowa.github.io/rekoreality/) se publikuje z kořene větve `main`. Lokální změny se na veřejný web dostanou až po nahrání do této větve. Sedm stránek služby včetně úvodu a formuláře zachovává `noindex, follow`. [Sitemap](sitemap.xml) obsahuje zbývajících deset stránek. Na projektových GitHub Pages soubor `robots.txt` v podadresáři nenahrazuje pravidla v kořeni hostitele. Při změně domény upravte `BASE` ve zdrojích, odkaz v `robots.txt` a znovu sestavte web.

Starší zprávy a náhledy v `output/` zachycují předchozí verze. K tomuto návrhu patří složka [redesign-2026-12-17](output/redesign-2026-12-17/).
