// Dados e helpers compartilhados pelas páginas.
// O acervo vive em data/cards.json (site 100% estático, sem backend).

export const PLACEHOLDER_IMG = 'img/placeholder.svg';

// Graduadoras já publicadas no site. As demais aparecem como "Em breve".
export const ACTIVE_GRADERS = ['GRADD', 'GBA Grading', 'AGS', 'CAPY', 'BRA', 'OCD', 'CGC', 'PSA', 'ARS', 'Beckett', 'BCTC', 'ACE', 'RPA', 'Manafix', 'PCG'];

let cardsPromise;

export function loadCards() {
  cardsPromise ??= fetch('data/cards.json', { cache: 'no-cache' }).then((res) => {
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  });
  return cardsPromise;
}

export function graderSlug(name) {
  return String(name ?? '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

export function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

// Só aceita http(s): evita `javascript:` vindo dos dados em atributos href/src.
export function safeUrl(value, fallback = '') {
  try {
    const url = new URL(value);
    return url.protocol === 'http:' || url.protocol === 'https:' ? url.href : fallback;
  } catch {
    return fallback;
  }
}

// Nota exibida: graduadoras por estrelas (BRA) mostram ★; cartas só autenticadas (final 0/nulo) mostram "A".
export function gradeLabel(grade) {
  if (grade?.stars) return '★'.repeat(grade.stars);
  const final = grade?.final;
  return final ? String(final) : 'A';
}

export function formatDateBR(isoDate) {
  const parts = String(isoDate ?? '').split('-');
  return parts.length === 3 ? `${parts[2]}/${parts[1]}/${parts[0]}` : String(isoDate ?? '');
}

export function formatBRL(value) {
  return Number(value).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

// Preços: TCGPlayer vem de data/prices.json (atualizado no deploy diário) e a PTAX é
// consultada na hora no Banco Central; se a consulta falhar, usa a última PTAX salva.
const PTAX_API = 'https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarPeriodo(dataInicial=@i,dataFinalCotacao=@f)';

async function fetchPtax() {
  const mdy = (offset) => {
    const [y, m, d] = new Date(Date.now() + offset * 864e5).toISOString().slice(0, 10).split('-');
    return `${m}-${d}-${y}`;
  };
  const url = `${PTAX_API}?@i='${mdy(-15)}'&@f='${mdy(0)}'&$orderby=dataHoraCotacao%20desc&$top=1&$format=json`;
  const res = await fetch(url, { signal: AbortSignal.timeout(6000) });
  if (!res.ok) throw new Error(`PTAX HTTP ${res.status}`);
  const row = (await res.json()).value[0];
  if (!(row?.cotacaoVenda > 0)) throw new Error('PTAX vazia');
  return { venda: row.cotacaoVenda, date: row.dataHoraCotacao.slice(0, 10) };
}

let pricingPromise;

export function loadPricing() {
  pricingPromise ??= Promise.all([
    fetch('data/prices.json', { cache: 'no-cache' }).then((res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    }),
    fetchPtax().catch((err) => { console.warn(err); return null; }),
    fetch('data/graded.json', { cache: 'no-cache' })
      .then((res) => (res.ok ? res.json() : {}))
      .catch((err) => { console.warn(err); return {}; }),
    fetch('data/liga.json', { cache: 'no-cache' })
      .then((res) => (res.ok ? res.json() : {}))
      .catch((err) => { console.warn(err); return {}; }),
  ]).then(([data, ptax, graded, liga]) => ({
    prices: data.prices, ptax: ptax ?? data.ptax, graded: graded.products ?? {}, liga: liga.prices ?? {},
  }));
  return pricingPromise;
}

// Graduadoras com vendas rastreadas no eBay (data/graded.json) e o prefixo usado lá.
const GRADED_SOURCES = { PSA: 'psa', CGC: 'cgc', Beckett: 'bgs', BGS: 'bgs', SGC: 'sgc', TAG: 'tag', ACE: 'ace' };
const GRADED_TABLE = [['PSA', 'psa'], ['CGC', 'cgc'], ['BGS', 'bgs'], ['SGC', 'sgc'], ['TAG', 'tag'], ['ACE', 'ace']];

function gradedEntry(card, graded) {
  const entry = card.tcgplayer && graded?.[String(card.tcgplayer.product_id)];
  const grade = Number(card.grade?.final);
  if (!entry?.grades || !(grade > 0) || (grade * 2) % 1) return null;
  return { entry, grade, suffix: Number.isInteger(grade) ? String(grade) : `${Math.floor(grade)}_5` };
}

// Vendas da mesma carta na mesma nota em cada graduadora rastreada; null sem dados.
// { grade, date, rows: [{ grader, own, sale: { usd, brl, n } | null }] }
export function gradedTable(card, { graded, ptax }) {
  const found = gradedEntry(card, graded);
  if (!found) return null;
  const { entry, grade, suffix } = found;
  const own = GRADED_SOURCES[card.grading_company];
  const rows = GRADED_TABLE.map(([grader, prefix]) => {
    const sale = entry.grades[prefix + suffix];
    return {
      grader,
      own: prefix === own,
      sale: sale ? { ...sale, brl: ptax ? sale.usd * ptax.venda : null } : null,
    };
  });
  return rows.some((row) => row.sale) ? { grade, date: entry.date, rows } : null;
}

// Preço de venda da carta graduada: a própria graduadora na mesma nota quando há vendas,
// senão a PSA na mesma nota como comparativo. { label, own, usd, brl, n, date } ou null.
export function gradedPrice(card, { graded, ptax }) {
  const found = gradedEntry(card, graded);
  if (!found) return null;
  const { entry, grade, suffix } = found;
  const own = GRADED_SOURCES[card.grading_company];
  const prefix = own && entry.grades[own + suffix] ? own : 'psa';
  const sale = entry.grades[prefix + suffix];
  if (!sale) return null;
  return {
    ...sale,
    label: `${prefix === 'bgs' ? 'BGS' : prefix.toUpperCase()} ${grade}`,
    own: prefix === own,
    date: entry.date,
    brl: ptax ? sale.usd * ptax.venda : null,
  };
}

// Venda da PSA na mesma nota, como referência para qualquer graduadora: { usd, brl, n } ou null.
export function psaReference(card, { graded, ptax }) {
  const found = gradedEntry(card, graded);
  const sale = found?.entry.grades[`psa${found.suffix}`];
  return sale ? { ...sale, brl: ptax ? sale.usd * ptax.venda : null } : null;
}

// { usd, brl, date } da carta, ou null quando o TCGPlayer não tem preço para essa versão.
export function cardPrice(card, { prices, ptax }) {
  const price = card.tcgplayer ? prices[card.id] : null;
  if (!price) return null;
  return { ...price, brl: ptax ? price.usd * ptax.venda : null };
}

// Preço da Liga Pokémon em reais, consultado manualmente (data/liga.json): mediana das últimas
// vendas na conservação equivalente à nota. { brl, min, max, n, condition, last_sale, date } ou null.
export function ligaPrice(card, { liga }) {
  return liga?.[card.id] ?? null;
}

// Data (ISO) da consulta mais recente à Liga, ou null.
export function ligaDate({ liga }) {
  return Object.values(liga ?? {}).map((price) => price.date).sort().at(-1) ?? null;
}

export function ligaBasis({ n, condition }) {
  return n === 1 ? `1 venda ${condition}` : `mediana de ${n} vendas ${condition}`;
}

export function formatPrice({ usd, brl }) {
  return `US$ ${formatBRL(usd)}${brl == null ? '' : ` · R$ ${formatBRL(brl)}`}`;
}

export function ptaxLabel(ptax) {
  if (!ptax) return 'PTAX indisponível';
  const rate = Number(ptax.venda).toLocaleString('pt-BR', { minimumFractionDigits: 4, maximumFractionDigits: 4 });
  return `PTAX venda de ${formatDateBR(ptax.date)}: R$ ${rate}`;
}

// Menu "Graduadoras" do topo: um link para a coleção de cada graduadora ativa.
export function renderGraderMenu() {
  const menu = document.querySelector('.nav-menu');
  if (!menu) return;
  const list = menu.querySelector('.nav-menu-list');
  list.innerHTML = ACTIVE_GRADERS
    .map((name) => `<a href="./#${escapeHtml(graderSlug(name))}">${escapeHtml(name)}</a>`).join('');
  list.addEventListener('click', (ev) => { if (ev.target.closest('a')) menu.open = false; });
  document.addEventListener('click', (ev) => { if (!menu.contains(ev.target)) menu.open = false; });
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') menu.open = false; });
}

renderGraderMenu();
