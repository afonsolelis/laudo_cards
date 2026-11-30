"""Gera site/data/prices.json com os preços do TCGPlayer (via tcgcsv.com, espelho diário).

Roda no deploy (ver .github/workflows/pages.yml). Só usa a biblioteca padrão.
Se um grupo falhar, mantém o último preço conhecido das cartas dele.
"""
import json
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'site' / 'data'
BASE = 'https://tcgcsv.com'
PTAX = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
        "CotacaoDolarPeriodo(dataInicial=@i,dataFinalCotacao=@f)"
        "?@i='{:%m-%d-%Y}'&@f='{:%m-%d-%Y}'&$orderby=dataHoraCotacao%20desc&$top=1&$format=json")


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'card-prices/1.0'})
    with urllib.request.urlopen(req, timeout=60) as res:
        return res.read().decode('utf-8')


def main():
    cards = json.loads((DATA / 'cards.json').read_text(encoding='utf-8'))
    out = DATA / 'prices.json'
    old = json.loads(out.read_text(encoding='utf-8')) if out.exists() else {}
    ptax = old.get('ptax')

    linked = {c['id']: c['tcgplayer'] for c in cards if c.get('tcgplayer')}
    prices = {k: v for k, v in old.get('prices', {}).items() if k in linked}
    groups = {}
    for card_id, ref in linked.items():
        groups.setdefault((ref['category_id'], ref['group_id']), []).append((card_id, ref))

    day = get(f'{BASE}/last-updated.txt').strip()[:10]
    for (category, group), items in groups.items():
        try:
            rows = json.loads(get(f'{BASE}/tcgplayer/{category}/{group}/prices'))['results']
        except (OSError, ValueError, KeyError) as err:
            print(f'::warning::grupo {category}/{group}: {err}')
            continue
        table = {(r['productId'], r['subTypeName']): r for r in rows}
        for card_id, ref in items:
            row = table.get((ref['product_id'], ref['sub_type']))
            market = row and row['marketPrice']
            if market:
                prices[card_id] = {'usd': market, 'date': day}
            else:
                print(f"::warning::sem preço para {card_id} ({ref['product_id']} {ref['sub_type']})")
        time.sleep(0.2)

    try:
        today = date.today()
        row = json.loads(get(PTAX.format(today - timedelta(days=15), today)))['value'][0]
        ptax = {'venda': row['cotacaoVenda'], 'date': row['dataHoraCotacao'][:10]}
    except (OSError, ValueError, KeyError, IndexError) as err:
        print(f'::warning::PTAX: {err}')

    result = {'ptax': ptax, 'prices': dict(sorted(prices.items()))}
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='')
    print(f'{len(prices)} preços de {len(linked)} cartas vinculadas; PTAX {ptax}')


if __name__ == '__main__':
    main()
