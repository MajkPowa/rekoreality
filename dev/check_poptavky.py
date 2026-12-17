"""Integration checks against a *local* Wrangler D1 test database."""
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import uuid


url = 'http://127.0.0.1:8793/api/poptavky'
site = 'https://majkpowa.github.io'
sample = dict(id=str(uuid.uuid4()), name='Test formuláře', town='Zlín', channel='tel',
              contact='+1 202 555 0147', role='owner', note='Test', consent=True, website='')


def call(status, body=sample, method='POST', origin=site):
    req = Request(url, method=method, headers={'Content-Type': 'application/json', 'Origin': origin},
                  data=json.dumps(body).encode() if method == 'POST' else None)
    try:
        response = urlopen(req, timeout=8)
    except HTTPError as exc:
        response = exc
    with response:
        assert response.status == status, (status, response.status, response.read())
        assert response.headers.get('Access-Control-Allow-Origin') == (site if origin == site else None)
        assert response.headers['Cache-Control'] == 'no-store'
        if status != 204:
            data = json.load(response)
            assert data['ok'] == (status == 201)
            assert set(data) == {'ok', 'reference' if status == 201 else 'error'}
            return data.get('reference')


if __name__ == '__main__':
    call(204, method='OPTIONS')
    call(403, origin='https://invalid.example')
    call(405, method='GET')
    call(413, {**sample, 'note': 'Z' * 9000})
    call(422, {**sample, 'consent': False})
    call(422, {**sample, 'contact': 'abc@example.org'})
    call(422, {**sample, 'website': 'spam'})
    call(422, {**sample, 'note': 'x' * 1001})
    receipt = call(201)
    assert receipt.startswith('RR-') and len(receipt) == 15
    assert receipt == call(201)
    call(409, {**sample, 'town': 'Brno'})
    print('Local API accepted the submission and retry, blocked invalid and conflicting requests.')
