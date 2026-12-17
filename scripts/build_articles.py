"""Render the checked-in Czech advice section. Run: python scripts/build_articles.py."""
from html import escape, unescape
import json
import math
import re

from layout import BASE, ROOT, ARROW, chrome, head, callout, photo

# Illustrations, separate from the photographs of real listings.
PHOTOS = {
    'rekonstrukce-domu-pred-prodejem': ('dum-po', 'Ilustrační pohled na opravený rodinný dům'),
    'co-opravit-pred-prodejem-domu': ('remeslo', 'Řemeslník při opravě omítky'),
    'jak-pripravit-dum-na-prodej': ('interier', 'Světlá kuchyně s jídelním stolem a dveřmi do zahrady'),
    'rozpocet-rekonstrukce-domu': ('rozpocet', 'Vzorky materiálů, metr a kalkulačka'),
    'dokumenty-k-prodeji-domu': ('dokumenty', 'Majitel si prohlíží stavební plán domu'),
    'prodej-zdedeneho-domu': ('klice', 'Klíče od domu a staré rodinné fotografie'),
}
PUBLISHED = '2026-09-28'
ORDER = [
    'rekonstrukce-domu-pred-prodejem',
    'co-opravit-pred-prodejem-domu',
    'jak-pripravit-dum-na-prodej',
    'rozpocet-rekonstrukce-domu',
    'dokumenty-k-prodeji-domu',
    'prodej-zdedeneho-domu',
]

def text(markup):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', markup)).split())

def load_articles():
    result = []
    for slug in ORDER:
        article = json.loads((ROOT / 'content/articles' / f'{slug}.json').read_text(encoding='utf-8'))
        assert article['slug'] == slug
        assert all(article.get(k) for k in ['title','seoTitle','description','category','lead','summary','sections'])
        ids = [section['id'] for section in article['sections']]
        assert len(set(ids)) == len(ids), f'Duplicate section ID in {slug}'
        assert all(re.fullmatch(r'[a-z0-9-]+', value) for value in ids)
        words = text(article['lead'] + ' ' + ' '.join(s['html'] for s in article['sections'])).split()
        article['wordCount'] = len(words)
        article['minutes'] = max(1, math.ceil(len(words) / 180))
        article['published'] = article.get('datePublished', PUBLISHED)
        article['modified'] = article.get('dateModified', article['published'])
        result.append(article)
    return result

def readable_date(value):
    months = ['ledna','února','března','dubna','května','června','července','srpna','září','října','listopadu','prosince']
    year, month, day = map(int, value[:10].split('-'))
    return f'{day}. {months[month - 1]} {year}'

def journal_head(title, description, path, schema, cover, article=False):
    graph = {'@context': 'https://schema.org', '@graph': schema}
    return head(title, description, path, '../', True, graph, cover,
                styles=['journal'], scripts=['journal'], article=article)


def breadcrumb_schema(title=None, url=None):
    items = [
        {'@type': 'ListItem', 'position': 1, 'name': 'Úvod', 'item': BASE},
        {'@type': 'ListItem', 'position': 2, 'name': 'Poradna', 'item': BASE + 'poradna/'},
    ]
    if title:
        items.append({'@type': 'ListItem', 'position': 3, 'name': title, 'item': url})
    return {'@type': 'BreadcrumbList', 'itemListElement': items}


def cover_image(article, eager=False):
    name, alt = PHOTOS[article['slug']]
    sizes = 'min(90vw, 1100px)' if eager else '(max-width: 600px) 90vw, (max-width: 960px) 44vw, 30vw'
    return photo(name, alt, prefix='../', eager=eager, sizes=sizes)


def story_link(article):
    return f'''<article class="story-item">
  {cover_image(article)}
  <div>
    <p class="story-meta"><span>{escape(article['category'])}</span>{article['minutes']} min čtení</p>
    <h3><a href="{article['slug']}.html">{escape(article['title'])}</a></h3>
  </div>
  {ARROW}
</article>'''


def article_summary(article):
    summary = article['summary']
    if isinstance(summary, list):
        return '<ul>' + ''.join(f'<li>{escape(item)}</li>' for item in summary) + '</ul>'
    return f'<p>{escape(summary)}</p>'


def article_sources(article):
    if not article.get('sources'):
        return ''
    links = ''.join(
        f'<li><a href="{escape(s["url"], quote=True)}" rel="noopener">{escape(s["title"])}</a></li>'
        for s in article['sources']
    )
    return f'''<section class="article-sources">
  <h2>Zdroje a další informace</h2>
  <p>Podklady k článku ze dne {readable_date(article["modified"])}.</p>
  <ul>{links}</ul>
</section>'''


def chapter(section):
    title = escape(section['title'])
    markup = section['html'].replace(
        '<div class="article-table">',
        f'<div class="article-table" tabindex="0" role="region" aria-label="{title}">',
    )
    return f'<section id="{section["id"]}"><h2>{title}</h2>{markup}</section>'


def build_article(article, by_slug, header, footer):
    path = 'poradna/' + article['slug'] + '.html'
    url = BASE + path
    cover = 'assets/media/' + PHOTOS[article['slug']][0] + '.webp'
    organization = {'@type': 'Organization', 'name': 'REKO Reality', 'url': BASE}
    schema = [breadcrumb_schema(article['title'], url), {
        '@type': 'BlogPosting', '@id': url + '#article', 'url': url, 'mainEntityOfPage': url,
        'headline': article['title'], 'description': article['description'], 'inLanguage': 'cs-CZ',
        'datePublished': article['published'], 'dateModified': article['modified'],
        'author': organization, 'publisher': organization, 'image': BASE + cover,
        'articleSection': article['category'], 'wordCount': article['wordCount'],
        'timeRequired': f'PT{article["minutes"]}M',
    }]
    toc = ''.join(
        f'<li><a href="#{s["id"]}">{escape(s["title"])}</a></li>' for s in article['sections']
    )
    body = '\n'.join(chapter(s) for s in article['sections'])
    related = [by_slug[s] for s in article['related'] if s in by_slug and s != article['slug']][:2]
    title = article['seoTitle'].removesuffix(' | REKOREALITY')
    heading = escape(article['title'])
    return journal_head(title, article['description'], path, schema, cover, article=True) + f'''
<body>
<a class="skip-link" href="#main-content">Přejít k obsahu</a>{header}
<main id="main-content" class="journal">
  <article aria-labelledby="article-title">
    <header class="shell">
      <nav class="breadcrumb" aria-label="Drobečková navigace">
        <a href="../index.html">Úvod</a><span aria-hidden="true">/</span>
        <a href="index.html">Poradna</a><span aria-hidden="true">/</span>
        <span aria-current="page">{escape(article['category'])}</span>
      </nav>
      <div class="journal-hero article-lead">
        <div>
          <h1 id="article-title">{heading}</h1>
          <p>{escape(article['lead'])}</p>
          <div class="article-byline">
            <span>REKO Reality</span>
            <time datetime="{article['published']}">{readable_date(article['published'])}</time>
            <span>{article['minutes']} min čtení</span>
          </div>
        </div>
        {cover_image(article, eager=True)}
      </div>
    </header>
    <div class="article-layout shell">
      <aside class="article-sidebar">
        <nav aria-label="Obsah článku">
          <details class="article-toc" open>
            <summary>V článku najdete</summary>
            <ol>{toc}</ol>
          </details>
        </nav>
        <a class="text-link" href="../kalkulacka.html">Spočítat vlastní variantu {ARROW}</a>
      </aside>
      <div class="article-body">
        <div class="article-summary">
          <span class="eyebrow">Ve zkratce</span>
          {article_summary(article)}
        </div>
        {body}
        {article_sources(article)}
        <a class="text-link" href="../kalkulacka.html">Propočítat prodej po opravách {ARROW}</a>
      </div>
    </div>
  </article>
  {callout('../')}
  <section class="story-library shell" aria-labelledby="related-title">
    <div class="story-aside">
      <h2 id="related-title">Související články</h2>
      <a class="text-link" href="index.html">Zpět do poradny {ARROW}</a>
    </div>
    <div class="story-grid">{''.join(story_link(item) for item in related)}</div>
  </section>
</main>{footer}
</body>
</html>
'''


def build_hub(articles, header, footer):
    featured = articles[0]
    path = 'poradna/'
    url = BASE + path
    title = 'Poradna pro majitele o prodeji a rekonstrukci domu'
    description = 'Praktické články o prodeji staršího domu, výběru oprav, rozpočtu, dokumentech a dědictví. Zjistěte, co připravit a podle čeho se rozhodovat.'
    cover = 'assets/media/' + PHOTOS[featured['slug']][0] + '.webp'
    items = [
        {'@type': 'ListItem', 'position': i + 1, 'name': a['title'], 'url': url + a['slug'] + '.html'}
        for i, a in enumerate(articles)
    ]
    schema = [breadcrumb_schema(), {
        '@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': title,
        'description': description, 'inLanguage': 'cs-CZ',
        'mainEntity': {'@type': 'ItemList', 'itemListElement': items},
    }]
    return journal_head(title, description, path, schema, cover) + f'''
<body>
<a class="skip-link" href="#main-content">Přejít k obsahu</a>{header}
<main id="main-content" class="journal">
  <section class="journal-hero shell">
    <div>
      <span class="eyebrow">Poradna pro majitele</span>
      <h1>Kdy se vyplatí opravit dům?</h1>
      <p>Porovnejte prodej před opravami a po nich. Na konkrétním příkladu uvidíte, kolik stojí i čas, kdy dům čeká na kupce.</p>
      <div class="story-action">
        <a class="btn" href="{featured['slug']}.html">Přečíst článek {ARROW}</a>
        <span>{featured['minutes']} min čtení</span>
      </div>
    </div>
    {cover_image(featured, eager=True)}
  </section>
  <section class="story-library shell" aria-labelledby="stories-title">
    <div class="story-aside">
      <span class="eyebrow">Další články</span>
      <h2 id="stories-title">Co si ujasnit před prodejem</h2>
      <p>Od prvního seznamu závad až po dokumenty pro kupujícího.</p>
      <a class="text-link" href="../kalkulacka.html">Vyzkoušet kalkulačku {ARROW}</a>
    </div>
    <div class="story-grid">{''.join(story_link(a) for a in articles[1:])}</div>
  </section>
  {callout('../')}
</main>{footer}
</body>
</html>
'''


def main():
    articles = load_articles()
    header, footer = chrome('poradna/', '../')
    out = ROOT / 'poradna'
    out.mkdir(exist_ok=True)
    by_slug = {article['slug']:article for article in articles}
    for article in articles:
        (out / (article['slug']+'.html')).write_text(build_article(article,by_slug,header,footer),encoding='utf-8')
    (out / 'index.html').write_text(build_hub(articles,header,footer),encoding='utf-8')
    properties = json.loads((ROOT/'content/properties.json').read_text(encoding='utf-8'))['properties']
    urls = [(BASE+'nemovitosti.html',max(p['verifiedAt'] for p in properties))]
    urls += [(BASE+'nemovitosti/'+p['slug']+'.html',p['verifiedAt']) for p in properties]
    urls += [(BASE+'poradna/',max(a['modified'] for a in articles))]+[(BASE+'poradna/'+a['slug']+'.html',a['modified']) for a in articles]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{escape(url)}</loc><lastmod>{date}</lastmod></url>\n' for url,date in urls)+'</urlset>\n'
    (ROOT/'sitemap.xml').write_text(sitemap,encoding='utf-8')
    print('Rendered advice hub and',len(articles),'articles:',sum(a['wordCount'] for a in articles),'words.')

if __name__ == '__main__':
    main()
