"""Smoke-test the site. The form API is mocked even when --base is public."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(p.relative_to(ROOT).as_posix() for pattern in ('*.html','nemovitosti/*.html','poradna/*.html') for p in ROOT.glob(pattern))
WIDTHS = (320, 390, 768, 1024, 1440)
errors = []


def expect(condition, message):
    if not condition:
        errors.append(message)
        print(message, flush=True)


def audit(page, tag, axe):
    if not axe:
        return
    page.add_script_tag(path=str(axe))
    for violation in page.evaluate('async () => (await axe.run()).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])'):
        expect(False, f'{tag}: {violation}')


def check_pages(page, base, axe):
    ids, links = {}, []
    for path in PAGES:
        url = urljoin(base, path)
        response = page.goto(url)
        expect(response.ok, path + ' failed to load')
        expect(page.locator('h1').count() == 1, path + ' missing or duplicate h1')
        for script in page.locator('script[type="application/ld+json"]').all():
            json.loads(script.text_content())
        id_list = page.locator('[id]').evaluate_all('els=>els.map(el=>el.id)')
        ids[path] = set(id_list)
        expect(len(ids[path]) == len(id_list), path + ' duplicate ID')
        for href in page.locator('a[href]').evaluate_all('links=>links.map(a=>a.href)'):
            if href.startswith(base):
                dest = urlsplit(href[len(base):])
                target = dest.path + ('index.html' if dest.path.endswith('/') else '')
                links.append((path, unquote(target), unquote(dest.fragment)))
        for width in WIDTHS:
            tag = f'{path} @ {width}'
            page.set_viewport_size(dict(width=width, height=900))
            page.evaluate("document.fonts.ready")
            page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            expect(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), tag+' horizontal overflow')
            expect(page.evaluate("Array.from(document.body.querySelectorAll('*')).every(el=>['','normal'].includes(getComputedStyle(el).fontStyle))"),tag+' italic style')
            if width in (320,1440):
                audit(page, tag, axe)
        images = page.evaluate("""async () => {
          const images = Array.from(document.querySelectorAll('img[src]'));
          await Promise.all(images.map(i=>{i.loading='eager';return i.decode().catch(()=>{})}));
          return images.filter(i=>!i.naturalWidth).map(i=>i.src)
        }""")
        expect(not images, path + ' broken images ' + str(images))
    for path,target,fragment in links:
        if target in ids:
            expect(not fragment or fragment in ids[target], f'{path}: unknown anchor {target}#{fragment}')
        else:
            expect((ROOT / target).is_file(), f'{path}: missing file {target}')
    print(f'Checked {len(PAGES)} pages at {len(WIDTHS)} widths and {len(links)} internal links.',flush=True)


def amount(page, name):
    return int(re.sub(r'[^0-9]', '',page.locator(name).inner_text()))


def is_form_request(req):
    dest = urlsplit(req.url)
    return req.method in ('POST', 'OPTIONS') and dest.path == '/api/poptavky' and not dest.query


def intercept_forms(page, base):
    origin = urlsplit(base)
    cors = {
        'Access-Control-Allow-Origin': f'{origin.scheme}://{origin.netloc}',
        'Access-Control-Allow-Methods': 'POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Credentials': 'true',
    }
    attempts = []

    def handle(route):
        req = route.request
        if req.method == 'GET':
            return route.continue_()
        # Fail closed if a form changes address or method. Never send test leads.
        if not is_form_request(req):
            expect(False, 'blocked unexpected request ' + req.url)
            return route.abort()
        if req.method == 'OPTIONS':
            return route.fulfill(status=204, headers=cors)
        try:
            body = json.loads(req.post_data or '')
        except ValueError:
            body = None
        if not isinstance(body, dict):
            expect(False, 'expected a JSON object in form request')
            return route.fulfill(status=400, headers=cors, json={'ok': False})
        attempts.append(body)
        expect(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', str(body.get('id')), re.I),
               'missing UUID for retry protection')
        expect(body.get('consent') is True, 'missing consent')
        expect(body.get('channel') == 'tel', 'invalid callback channel')
        if len(attempts) == 1:
            return route.fulfill(status=503, headers=cors, json={'ok': False, 'error': 'unavailable'})
        return route.fulfill(status=201, headers=cors, json={'ok': True, 'reference': 'RR-12345678ABCD'})

    page.context.route('**/*', handle)
    page.on('download', lambda _: expect(False, 'unexpected file download'))
    return attempts


def check_phone(body, expected):
    phone = re.sub(r'[\s().-]', '', str(body.get('contact')))
    expect(phone in (expected, '+420'+expected), 'missing phone')


def exercise(page, base, engine):
    attempts = intercept_forms(page, base)
    page.set_viewport_size(dict(width=390, height=844))
    page.goto(base)
    page.click('#burger')
    expect(page.is_visible('#navsheet'),'mobile menu did not open')
    page.keyboard.press('Escape')
    expect(not page.is_visible('#navsheet'),'mobile menu did not close')
    slider = page.locator('.compare input')
    slider.press('ArrowRight')
    expect(slider.input_value() == '51','keyboard comparison')
    box = slider.bounding_box()
    page.mouse.click(box['x'] + box['width'] * .25, box['y'] + box['height'] * .5)
    expect(22 <= int(slider.input_value()) <= 28,'tap comparison')
    page.click('.movie-link')
    expect(page.is_visible('#movie'), 'missing movie')
    page.click('#movie summary')
    expect(page.is_visible('#movie details p'), 'missing transcript')
    if engine == 'chrome':
        page.locator('video').evaluate('v => v.play()')
        page.wait_for_function('document.querySelector("video").currentTime>0.1')
    page.keyboard.press('Escape')
    page.wait_for_function("document.querySelector('video').paused")
    page.click('[data-price="4800000"]')
    expect(amount(page, '#sale-owner') == 3722400,'loss on homepage')
    page.click('#full-model')
    page.wait_for_url('**/kalkulacka.html?cena=4800000', wait_until='domcontentloaded')
    expect(amount(page, '#out-ownerTotal') == 3722400,'loss on calculator')
    page.click('#calc-reset')
    expect(amount(page, '#out-ownerTotal') == 4446800,'default outcome')
    page.click('#formular a')
    page.wait_for_url('**/poptavka.html', wait_until='domcontentloaded')
    page.click('#request-submit')
    expect(page.is_visible('#request-location-error'),'missing town error')
    page.fill('#request-location','Zlín')
    page.click('#request-submit')
    page.fill('#request-name','Jana Testovací')
    page.fill('#request-contact','test@example.org')
    page.click('#request-submit')
    expect(page.is_visible('#request-contact-error'),'e-mail was accepted instead of a phone number')
    page.fill('#request-contact','777 000 001')
    page.click('#request-submit')
    expect(page.is_visible('#request-consent-error'), 'missing consent error')
    expect(not attempts, 'invalid form was sent')
    page.check('#request-consent')
    page.click('#request-submit')
    page.locator('#request-network').wait_for()
    expect(not page.is_visible('#request-result'), 'false confirmation after server error')
    expect(re.sub(r'\D', '', page.input_value('#request-contact')).endswith('777000001'), 'lost phone after error')
    page.click('#request-submit')
    page.locator('#request-result').wait_for()
    expect('RR-12345678ABCD' in page.inner_text('#request-result'), 'missing reference')
    expect(not page.locator('#request-download, #request-result [download]').count(), 'download still offered')
    expect(len(attempts) == 2 and attempts[0].get('id') == attempts[1].get('id'), 'unsafe retry')
    for body in attempts:
        expect(body.get('town') == 'Zlín' and body.get('name') == 'Jana Testovací', 'missing name or town')
        check_phone(body, '777000001')
    page.goto(base+'pro-maklere.html')
    page.click('.header-cta')
    page.wait_for_url('**/poptavka.html?role=agent', wait_until='domcontentloaded')
    expect(page.input_value('#request-role')=='agent','agent handoff')
    page.fill('#request-location','Praha')
    page.click('#request-submit')
    page.fill('#request-name','Jan Testovací')
    page.fill('#request-contact','777000000')
    page.check('#request-consent')
    page.click('#request-submit')
    page.locator('#request-result').wait_for()
    expect(len(attempts) == 3 and attempts[2].get('id') != attempts[1].get('id'), 'reused lead ID')
    phone = attempts[-1] if attempts else {}
    expect(phone.get('role') == 'agent' and phone.get('town') == 'Praha' and phone.get('name') == 'Jan Testovací',
           'missing agent details')
    check_phone(phone, '777000000')
    page.goto(base+'faq.html')
    page.fill('#faq-search','zastava')
    expect(page.locator('.faq-group details:visible').count() > 0,'FAQ search')
    page.goto(base+'nemovitosti.html')
    page.evaluate('document.fonts.ready')
    page.click('[data-filter=house]')
    page.locator('[data-filter=house][aria-pressed=true]').wait_for()
    expect(page.locator('.estate-card:visible').count()==1,'catalog filter')
    page.click('.estate-card:visible .text-link')
    page.click('[data-show-all]')
    page.keyboard.press('ArrowLeft')
    expect(page.inner_text('#lightbox-count')=='8 / 8','gallery')
    page.keyboard.press('Escape')
    print(f'Checked flows in {engine}.',flush=True)


def run():
    args = argparse.ArgumentParser()
    args.add_argument('--base', default='http://127.0.0.1:4173/')
    args.add_argument('--axe', type=Path)
    args.add_argument('--engine', choices=['chrome','chromium','firefox','webkit'], default='chrome')
    args.add_argument('--flows-only', action='store_true')
    args.add_argument('--browser-binary')
    opt = args.parse_args()
    opt.base = opt.base.rstrip('/') + '/'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome') if opt.engine == 'chrome' else getattr(pw,opt.engine).launch(executable_path=opt.browser_binary)
        page = browser.new_page(reduced_motion='reduce', service_workers='block')
        page.set_default_timeout(12000)
        page.on('pageerror', lambda e: expect(False, f'{page.url} script error {e}'))
        page.on('response', lambda r: expect(r.status<400 or (r.status == 503 and is_form_request(r.request)), f'{r.status} {r.url}'))
        page.on('request', lambda r: expect((r.method == 'GET' and r.url.startswith((opt.base, 'blob:'))) or
                                            is_form_request(r), 'unexpected request '+r.url))
        if not opt.flows_only:
            check_pages(page, opt.base, opt.axe)
        exercise(page,opt.base,opt.engine)
        browser.close()
    if errors:
        raise SystemExit(f'{len(errors)} issues')
    print('OK')


if __name__ == '__main__':
    run()
