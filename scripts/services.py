"""Preserve the editable main element on the service pages and rebuild their shared layout."""
import re
from layout import ROOT, chrome, head

PAGES = {
    'poptavka': ('Nezávazné posouzení domu před prodejem', 'Chcete před prodejem opravit dům? Vyplňte obec, jméno a telefonní číslo. Zavoláme vám a probereme stav domu i plánovaný termín prodeje.'),
    'kalkulacka': ('Kalkulačka rekonstrukce před prodejem', 'Kolik vám zůstane po prodeji domu? Modelově porovnejte různé prodejní ceny, náklady a podíl na zhodnocení.'),
    'jak-to-funguje': ('Jak probíhá rekonstrukce před prodejem', 'Kdo zaplatí práce, jak se schvaluje rozpočet, k čemu slouží zástava a co se odečítá z prodejní ceny domu.'),
    'pro-majitele': ('Prodej staršího domu pro majitele', 'Zvažujete opravy staršího nebo zděděného domu? Zjistěte, kdy se vyplatí počkat na rekonstrukci a jak probíhá posouzení.'),
    'pro-maklere': ('Spolupráce s realitními makléři', 'Společně s klientem můžete zvážit rekonstrukci domu před prodejem. Podívejte se, co řeší makléř, majitel a REKO Reality.'),
    'faq': ('Časté dotazy k rekonstrukci a prodeji', 'Odpovědi na otázky k financování rekonstrukce, nákladům, zástavě, prodeji a posouzení domu.'),
}


def sync_services():
    for name, (title, description) in PAGES.items():
        filename = name + '.html'
        path = ROOT / filename
        source = path.read_text(encoding='utf-8')
        content = re.search(r'<main id="main-content".*?</main>', source, re.S)[0]
        header, footer = chrome(filename)
        module = {'kalkulacka': 'calculator', 'poptavka': 'request'}.get(name)
        meta = head(title, description, filename, styles=[module or 'service-pages'], scripts=['model', module] if module == 'calculator' else [module or 'ui'])
        path.write_text(f'''{meta}<body>
<a class="skip-link" href="#main-content">Přejít k obsahu</a>
{header}
{content}
{footer}
</body></html>
''', encoding='utf-8')


if __name__ == '__main__':
    sync_services()
