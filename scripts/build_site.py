"""Build the homepage, listings and property galleries. --all refreshes all 17 pages."""
from html import escape
import json
import sys

import build_articles
from home import build_home
from layout import ROOT, BASE, ARROW, EXTERNAL, head, chrome, callout
from services import sync_services


def img(photo, prefix='', eager=False, sizes='(max-width: 700px) 90vw, 45vw'):
    src = prefix + photo['src']
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'''<img src="{src}" srcset="{prefix}{photo['smallSrc']} 768w, {src} {photo['width']}w" sizes="{sizes}" width="{photo['width']}" height="{photo['height']}" alt="{escape(photo['alt'])}" {loading} decoding="async">'''


def price(p):
    return f"{p['price']:,}".replace(',', ' ') + ' Kč'


def date(p):
    return build_articles.readable_date(p['verifiedAt'])


def property_card(p, prefix='', eager=False, home=False):
    url = prefix + 'nemovitosti/' + p['slug'] + '.html'
    third = f"Pozemek {p['landArea']} m²" if p.get('landArea') else f"Terasa {p['terraceArea']} m²"
    title = escape(p['title'])
    level = 3 if home else 2
    caption = '' if home else f'<p class="listing-price">{price(p)} <span>v nabídce z {date(p)}</span></p>'
    cover = p['photos'][1] if home and p['type'] == 'house' else p['photos'][0]
    return f'''<article class="estate-card" data-property-type="{p['type']}">
<a class="estate-card-photo" href="{url}" tabindex="-1" aria-label="{len(p['photos'])} fotografií – {title}">{img(cover, prefix, eager)}
<span class="photo-count">{len(p['photos'])} fotografií</span></a>
<div class="estate-card-content">
<div class="estate-specs"><span>{p['layout']}</span><span>{p['area']} m²</span><span>{third}</span></div>
<h{level}><a href="{url}">{title}</a></h{level}>
{caption}
<a href="{url}" class="text-link">Prohlédnout realizaci {ARROW}</a></div>
</article>'''


def build_catalog(properties):
    header, footer = chrome('nemovitosti.html')
    graph = {'@context':'https://schema.org','@type':'CollectionPage','name':'Realizace | REKO Reality',
             'url':BASE+'nemovitosti.html','mainEntity':{'@type':'ItemList','itemListElement':[
                 {'@type':'ListItem','position':i+1,'name':p['title'],'url':BASE+'nemovitosti/'+p['slug']+'.html'}
                 for i,p in enumerate(properties)]}}
    meta = head('Realizace a nabídky nemovitostí', 'Dům v Hlinsku a byt v Karlštejně. Fotografie interiérů, parametry dokončených realizací a odkazy na původní inzeráty.', 'nemovitosti.html', index=True, graph=graph,
                image_path=properties[0]['photos'][0]['src'], styles=['estate'], scripts=['estate'])
    return f'''{meta}<body class="catalog-page">
<a class="skip-link" href="#main-content">Přejít k obsahu</a>{header}
<main id="main-content">
<section class="catalog-header shell">
<span class="eyebrow">Realizace REKO Reality</span>
<h1>Dokončené nemovitosti</h1>
<p>Projděte si skutečné fotografie domu v Hlinsku a bytu v Karlštejně. V detailu najdete parametry i odkaz na původní nabídku.</p>
</section>
<section class="catalog-results shell" aria-label="Realizace">
<div class="property-filters" role="group" aria-label="Typ nemovitosti" data-filter-controls hidden>
<button type="button" data-filter="all" aria-pressed="true">Všechny</button>
<button type="button" data-filter="house" aria-pressed="false">Domy</button>
<button type="button" data-filter="apartment" aria-pressed="false">Byty</button></div>
<p id="property-result-count" role="status">2 nemovitosti</p>
<div class="estate-grid">{''.join(property_card(p, eager=True) for p in properties)}</div>
<p class="listing-update">Částky vycházejí z původních inzerátů. Aktuální cenu a dostupnost ověřte u prodejce.</p>
</section>
{callout()}</main>
{footer}</body></html>
'''


def build_detail(p, others):
    header, footer = chrome('nemovitosti.html', '../')
    path = 'nemovitosti/' + p['slug'] + '.html'
    gallery = ''.join(f'''<a class="property-photo" href="../{photo['src']}" data-gallery-item data-caption="{escape(photo['alt'])}" aria-label="Zvětšit fotografii {i+1}. {escape(photo['alt'])}">
{img(photo,'../',i<3,'(max-width:700px) 90vw, 62vw' if i == 0 else '34vw')}
<span class="photo-expand" aria-hidden="true">{EXTERNAL}</span></a>''' for i,photo in enumerate(p['photos']))
    facts = ''.join(f'<div><dt>{escape(f["label"])}</dt><dd>{escape(f["value"])}</dd></div>' for f in p['facts'])
    third = ('Pozemek',f"{p['landArea']} m²") if p.get('landArea') else ('Terasa',f"{p['terraceArea']} m²")
    specs = [('Dispozice',p['layout']), ('Užitná plocha',f"{p['area']} m²"), third, ('Energetická třída',p['energyClass'])]
    summary = ''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for label,value in specs)
    graph = {'@context':'https://schema.org','@graph':[
        {'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'Úvod','item':BASE},
            {'@type':'ListItem','position':2,'name':'Realizace','item':BASE+'nemovitosti.html'},
            {'@type':'ListItem','position':3,'name':p['title'],'item':BASE+path}]},
        {'@type':'WebPage','url':BASE+path,'name':p['title'],'description':p['description'],'dateModified':p['verifiedAt'],
         'image':[BASE+photo['src'] for photo in p['photos']]}]}
    meta = head(p['title'], p['description'], path, '../', True, graph, p['photos'][0]['src'], styles=['estate'], scripts=['estate'])
    return f'''{meta}<body class="property-page">
<a class="skip-link" href="#main-content">Přejít k obsahu</a>{header}
<main id="main-content">
<div class="property-heading shell">
<nav class="breadcrumb" aria-label="Drobečková navigace"><a href="../index.html">Úvod</a><span aria-hidden="true">/</span><a href="../nemovitosti.html">Realizace</a><span aria-hidden="true">/</span><span aria-current="page">{escape(p['locality'])}</span></nav>
<h1>{escape(p['title'])}</h1>
<dl class="property-summary">{summary}</dl></div>
<section class="property-media shell" aria-label="Fotografie nemovitosti">
<div class="property-gallery">{gallery}</div>
<div class="gallery-bottom"><p>Fotografie z prodejního inzerátu na Sreality.cz</p>
<button class="btn outline" type="button" data-show-all hidden>Zobrazit všech {len(p['photos'])} fotografií {ARROW}</button></div>
</section>
<div class="property-body shell">
<div class="property-main">
<section class="property-description"><h2>O nemovitosti</h2><p>{escape(p['description'])}</p></section>
<section class="property-facts"><h2>Parametry</h2><dl>{facts}</dl></section>
</div>
<aside class="property-enquiry" aria-label="Cena a prohlídka">
<span class="eyebrow">Nabídková cena</span><strong>{price(p)}</strong>
<p>V inzerátu z {date(p)}. Aktuální cenu, dostupnost a termín prohlídky ověřte přímo u prodejce.</p>
<a class="btn" href="{escape(p['sourceUrl'])}" target="_blank" rel="noopener">Inzerát na Sreality.cz {EXTERNAL}</a>
<hr>
<b>Plánujete prodej svého domu?</b>
<p>Zjistěte, jaké opravy mají smysl před prodejem.</p>
<a class="text-link" href="../poptavka.html">Posoudit můj dům {ARROW}</a></aside>
</div>
<section class="other-property shell"><h2>Další realizace</h2>
<div class="estate-grid">{''.join(property_card(other, '../', home=True) for other in others)}</div></section>
<dialog id="property-lightbox" class="property-lightbox" aria-label="Fotogalerie nemovitosti">
<div class="lightbox-top"><span id="lightbox-count"></span><button type="button" data-lightbox-close aria-label="Zavřít fotogalerii">Zavřít <span aria-hidden="true">×</span></button></div>
<div class="lightbox-image-wrap"><button type="button" data-lightbox-prev aria-label="Předchozí fotografie">←</button><img id="lightbox-image" alt=""><button type="button" data-lightbox-next aria-label="Další fotografie">→</button></div>
<p id="lightbox-caption" aria-live="polite"></p></dialog>
</main>{footer}</body></html>
'''


def main():
    properties = json.loads((ROOT / 'content/properties.json').read_text(encoding='utf-8'))['properties']
    cards = ''.join(property_card(p, home=True) for p in properties)
    (ROOT / 'index.html').write_text(build_home(cards), encoding='utf-8')
    (ROOT / 'nemovitosti.html').write_text(build_catalog(properties), encoding='utf-8')
    (ROOT / 'nemovitosti').mkdir(exist_ok=True)
    for p in properties:
        path = ROOT / 'nemovitosti' / (p['slug'] + '.html')
        path.write_text(build_detail(p, [other for other in properties if other != p]), encoding='utf-8')
    if '--all' in sys.argv:
        sync_services()
        build_articles.main()
    print('Rendered homepage, catalogue and', len(properties), 'property pages.')


if __name__ == '__main__':
    main()
