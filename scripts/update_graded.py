"""Gera site/data/graded.json com preços de vendas de cartas graduadas (eBay, por nota).

Fonte: API do PokemonPriceTracker (plano gratuito: 100 créditos/dia, 2 por carta com
includeEbay). Para caber no plano, cada execução diária atualiza só as MAX_CARDS cartas
com dado mais antigo; a coleção inteira roda em poucos dias.

O ponto de partida é o graded.json já publicado no site, então nada precisa ser
versionado. Em push (ou sem PPT_API_KEY) o script só repete esse arquivo, sem gastar
créditos. Só usa a biblioteca padrão.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'site' / 'data'
LIVE = 'https://afonsolelis.github.io/laudo_cards/data/graded.json'
API = 'https://www.pokemonpricetracker.com/api/v2/cards'
MAX_CARDS = 45  # 90 créditos; sobra margem para chamadas manuais
LANGUAGES = {3: None, 85: 'japanese'}  # categorias Pokémon do TCGplayer
GRADE_KEY = re.compile(r'^(psa|cgc|bgs|sgc|tag|ace)(\d+(?:_5)?)$')


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'card-prices/1.0', **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.loads(res.read().decode('utf-8')), res.headers


def load_previous():
    try:
        return get_json(LIVE)[0]
    except (OSError, ValueError) as err:
        print(f'::warning::graded.json publicado indisponível ({err}); usando o do repositório')
    path = DATA / 'graded.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def bucket_price(bucket):
    smart = bucket.get('smartMarketPrice')
    smart = smart.get('price') if isinstance(smart, dict) else smart
    for value in (smart, bucket.get('medianPrice'), bucket.get('averagePrice')):
        if isinstance(value, (int, float)) and value > 0:
            return round(value, 2)
    return None


def parse_grades(card):
    sales = ((card or {}).get('ebay') or {}).get('salesByGrade') or {}
    grades = {}
    for key, bucket in sales.items():
        if not GRADE_KEY.match(key) or not isinstance(bucket, dict):
            continue
        usd = bucket_price(bucket)
        if usd:
            count = bucket.get('salesCount', bucket.get('count'))
            grades[key] = {'usd': usd, 'n': count} if isinstance(count, int) else {'usd': usd}
    return dict(sorted(grades.items()))


def fetch(product_id, language, key):
    params = f'tcgPlayerId={product_id}&includeEbay=true'
    if language:
        params += f'&language={language}'
    try:
        payload, headers = get_json(f'{API}?{params}', {'Authorization': f'Bearer {key}'})
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return {}, None
        raise
    data = payload.get('data')
    card = data[0] if isinstance(data, list) and data else data
    remaining = headers.get('X-RateLimit-Daily-Remaining')
    return parse_grades(card if isinstance(card, dict) else None), remaining


def main():
    cards = json.loads((DATA / 'cards.json').read_text(encoding='utf-8'))
    products = {}
    for card in cards:
        ref = card.get('tcgplayer')
        if ref and ref['category_id'] in LANGUAGES:
            products[str(ref['product_id'])] = LANGUAGES[ref['category_id']]

    old = load_previous().get('products', {})
    result = {pid: old[pid] for pid in products if pid in old}

    key = os.environ.get('PPT_API_KEY')
    event = os.environ.get('GITHUB_EVENT_NAME', 'local')
    if key and event != 'push':
        queue = sorted(products, key=lambda pid: result.get(pid, {}).get('date', ''))[:MAX_CARDS]
        today = date.today().isoformat()
        done = 0
        for pid in queue:
            try:
                grades, remaining = fetch(pid, products[pid], key)
            except urllib.error.HTTPError as err:
                print(f'::warning::PokemonPriceTracker {pid}: HTTP {err.code}')
                if err.code in (401, 403, 429):
                    break
                continue
            except (OSError, ValueError) as err:
                print(f'::warning::PokemonPriceTracker {pid}: {err}')
                continue
            result[pid] = {'date': today, 'grades': grades}
            done += 1
            if remaining is not None and remaining.isdigit() and int(remaining) < 2:
                break
            time.sleep(1.1)  # limite de 60 chamadas por minuto
        print(f'{done} cartas atualizadas; créditos restantes hoje: {remaining if done else "?"}')
    else:
        print(f'sem consulta à API (evento {event}, chave {"presente" if key else "ausente"})')

    out = {'products': dict(sorted(result.items()))}
    (DATA / 'graded.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n',
                                      encoding='utf-8', newline='')
    with_data = sum(1 for p in result.values() if p.get('grades'))
    print(f'{len(result)} de {len(products)} cartas consultadas; {with_data} com vendas graduadas')


if __name__ == '__main__':
    main()
