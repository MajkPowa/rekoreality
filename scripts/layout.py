"""Shared markup for every page, including nested articles and listings."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://rekorealitka.cz/'
VERSION = '20261223-1'
ARROW = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"/></svg>'
EXTERNAL = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"/></svg>'
MARK = '''<svg viewBox="0 0 46 41" fill="currentColor" aria-hidden="true">
<path d="M0 17 19 1l19 16v23H26V21l-7-6-7 6v19H0Z"/>
<path d="M26 1h7l13 11v28h-5V15Z" fill="#ffca2c"/>
</svg>'''


def brand(prefix):
    return f'<a class="brand" href="{prefix}index.html" aria-label="RekoReality – úvod">{MARK}<span>Reko<span>Reality</span></span></a>'


def chrome(active='', prefix=''):
    links = [('jak-to-funguje.html', 'Jak to funguje'), ('nemovitosti.html', 'Realizace'),
             ('kalkulacka.html', 'Kalkulačka'), ('poradna/', 'Poradna'), ('faq.html', 'Časté dotazy')]

    def link(href, label):
        state = ' aria-current="page"' if href == active else ''
        if href.endswith('/'):
            href += 'index.html'
        return f'<a href="{prefix}{href}"{state}>{label}</a>'

    nav = ''.join(link(*item) for item in links)
    more = link('pro-majitele.html', 'Pro majitele') + link('pro-maklere.html', 'Pro makléře')
    request = 'poptavka.html?role=agent' if active == 'pro-maklere.html' else 'poptavka.html'
    label = 'Posoudit<span> klientův</span> dům' if active == 'pro-maklere.html' else 'Posoudit<span> můj</span> dům'
    cta = f'<a class="btn dark header-cta" href="{prefix}{request}"><b>{label}</b> {EXTERNAL}</a>'
    if active == 'poptavka.html':
        cta = f'<a class="btn outline header-cta" href="index.html">Zpět na úvod</a>'
    header = f'''<header class="site-header">
<div class="shell header-inner">
{brand(prefix)}
<nav class="desktop-nav" aria-label="Hlavní navigace">{nav}</nav>
{cta}
<button class="menu-toggle" id="burger" type="button" aria-label="Otevřít menu" aria-expanded="false" aria-controls="navsheet"><span></span><span></span></button>
</div>
<nav class="mobile-menu" id="navsheet" aria-label="Mobilní navigace" hidden>
{link('index.html','Úvod')}{nav}{more}
<a class="btn" href="{prefix}{request}">Přejít k formuláři {ARROW}</a></nav>
</header>
<div id="public-intake-banner" class="public-intake-banner"><p class="shell"><strong>Připravujeme spuštění služby.</strong> Tento web je informační, příjem poptávek je dočasně pozastaven. Modelové výpočty nejsou závaznou nabídkou financování ani příslibem prodeje či zisku.</p></div>'''
    footer = f'''<footer class="site-footer"><div class="shell"><div class="footer-grid">
<div class="footer-brand">{brand(prefix)}
<p>Zajistíme a zaplatíme opravy před prodejem. Náklady a podíl na zhodnocení vyrovnáme po prodeji.</p></div>
<div class="footer-col"><h2>Prodej domu</h2>{link(*links[0])}{more}{link('poptavka.html','Posouzení domu')}</div>
<div class="footer-col"><h2>Užitečné odkazy</h2>{link('nemovitosti.html','Realizace a nabídky')}{link(*links[2])}{link(*links[3])}{link(*links[4])}</div>
</div><div class="footer-bottom"><span>© 2026 REKO Reality</span>{link('poptavka.html#soukromi','Jak zpracováváme osobní údaje')}</div>
</div></footer>'''
    return header, footer


def head(title, desc, path, prefix='', index=False, graph=None, image_path='assets/media/dum-po.webp',
         styles=(), scripts=(), article=False):
    schema = ''
    if graph:
        data = json.dumps(graph, ensure_ascii=False).replace('<', '\\u003c')
        schema = f'<script type="application/ld+json">{data}</script>'
    stylesheets = '\n'.join(f'<link rel="stylesheet" href="{prefix}assets/css/{file}.css?v={VERSION}">' for file in ('site', *styles))
    js = '\n'.join(f'<script src="{prefix}assets/js/{file}.js?v={VERSION}" defer></script>' for file in ('main', *scripts))
    return f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | REKO Reality</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if index else 'noindex, follow'}">
<link rel="canonical" href="{BASE+path}">
<meta name="theme-color" content="#faf9f5">
<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:locale" content="cs_CZ">
<meta property="og:site_name" content="REKO Reality">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE+image_path}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}assets/img/favicon.svg">
{stylesheets}
{js}
{schema}
</head>
'''


def photo(name, alt='', prefix='', eager=False, sizes='(max-width: 760px) 90vw, 45vw'):
    house = name.startswith('dum-')
    width, height = (1402,1122) if house else (1536,1024)
    path = prefix + 'assets/media/' + name
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{path}.webp" srcset="{path}-768.webp 768w, {path}.webp {width}w" sizes="{sizes}" alt="{escape(alt)}" width="{width}" height="{height}" {loading} decoding="async">'


def callout(prefix=''):
    return f'''<section class="owner-callout shell"><div>
<h2>Co se vyplatí opravit u vás?</h2>
<p>Stačí obec, vaše jméno a telefonní číslo. Zavoláme vám a probereme stav domu i termín prodeje.</p>
</div><a class="btn dark" href="{prefix}poptavka.html">Posoudit můj dům {ARROW}</a></section>'''
