# Schema de cadastro de carta

Este guia descreve o formato de uma carta em `site/data/cards.json`, validado
por `scripts/card_admin.py` desta skill. Se houver divergência, o arquivo atual
é a fonte de verdade e esta referência deve ser atualizada no mesmo trabalho.

## Payload

Campos obrigatórios no nível superior:

| Campo | Tipo | Regra |
|---|---|---|
| `name` | string | Nome curto exibido na galeria |
| `number` | string | Número impresso, preservando formato |
| `full_name` | string | Título completo da carta |
| `set_name` | string | Coleção/set |
| `year` | inteiro | Ano de lançamento |
| `grading_company` | string | Mesma grafia já usada no acervo |
| `certificate_number` | string | Certificado como texto |
| `grade` | objeto | Exige `final` (número ou `null`) |
| `links` | objeto | Pode ser `{}` |

Campos opcionais (o utilitário grava `null` quando ausentes):

| Campo | Tipo | Observação |
|---|---|---|
| `id` | string | Único, usado em `laudo.html?id=`. Omitido: `<graduadora>-<certificado>` |
| `rarity` | string ou null | Reaproveite um valor da lista abaixo |
| `pokemon_type` | string ou null | Reaproveite um valor da lista abaixo; `null` se não for Pokémon |
| `language` | string ou null | Reaproveite um valor da lista abaixo |
| `illustrator_name` | string ou null | Artista/ilustrador impresso |
| `grading_year` | inteiro ou null | Ano da certificação |
| `acquisition_price` | número ou null | Valor pago, nunca estimativa de mercado |
| `added_date` | `YYYY-MM-DD` ou null | O utilitário preenche a data atual se ausente |
| `created_at` | ISO 8601 ou null | O utilitário preenche o instante atual se ausente |
| `available_for_trade` | boolean | Padrão `false` |
| `cert_link` | URL ou null | Consulta pública oficial |
| `image_front_url` | URL ou null | Obrigatória para inclusão normal |
| `image_back_url` | URL ou null | Obrigatória para inclusão normal |
| `grader_notes_markdown` | string ou null | Observações técnicas exibidas no laudo |
| `card_history` | string ou null | Proveniência/histórico exibido no laudo |
| `history_markdown` | string ou null | Legado; não usar em novos cadastros |
| `tcgplayer` | objeto ou null | Produto usado para o preço; veja abaixo |

`grade`:

```json
{
  "centering": null,
  "corners": null,
  "edges": null,
  "surface": null,
  "final": 9.0,
  "description": "Mint"
}
```

As quatro subgrades são opcionais. Os valores presentes devem ser numéricos
entre 0 e 10 e reproduzir o rótulo da graduadora. Carta apenas autenticada, sem
nota, usa `final: null` (o site mostra "A"). Graduadoras que avaliam por
estrelas, como a BRA, levam também `stars` (inteiro de 1 a 5).

`links` aceita apenas:

```json
{
  "tcg_player": null,
  "price_charting": null,
  "liga_pokemon": null,
  "myp_cards": null,
  "ebay": null
}
```

`tcgplayer` identifica o produto que `scripts/update_prices.py` usa para buscar
o preço. Use `null` quando o TCGplayer não tiver anúncio para aquela versão:

```json
{
  "category_id": 3,
  "group_id": 23821,
  "product_id": 610522,
  "sub_type": "Holofoil",
  "reference": "versão em inglês",
  "note": null
}
```

`category_id`, `group_id` e `product_id` são inteiros e `sub_type` é obrigatório;
`reference` e `note` são textos livres ou `null`.

## Valores recomendados

O arquivo não impõe listas fechadas e o acervo tem variações de grafia. Em
cartas novas, prefira os valores abaixo ou um que já exista em `cards.json`.

### Raridade

- `Comum (●)`
- `Incomum (◆)`
- `Rara (★)`
- `Rara Dupla (★★)`
- `Rara Ultra (★★ holográfica)`
- `Ilustração Rara (Rare Illustration)`
- `Ilustração Rara Especial (Special Illustration Rare - SIR/SAR)`
- `Rara Hiper / Secreta (★★★ dourada)`
- `Rara Holofoil`
- `Rara Reversa (Reverse Holo)`
- `Ultra Rara (Estrela Branca)`
- `Secret Rare`
- `Radiant`
- `Promo (★ PROMOG / P)`
- `Cartas de Subconjunto (Subset)`
- `Ace Spec`
- `Prism Star`

### Tipo

- `Grass (Planta)`
- `Fire (Fogo)`
- `Water (Água)`
- `Lightning (Elétrico)`
- `Psychic (Psíquico)`
- `Fighting (Lutador)`
- `Darkness (Sombrio)`
- `Metal (Metálico)`
- `Fairy (Fada)`
- `Dragon (Dragão)`
- `Colorless (Incolor)`
- `Stellar (Estelar)`
- `Trainer (Treinador)`
- `Energy (Energia)`

### Idioma

- `Inglês (English)`
- `Português (Portuguese)`
- `Japonês (Japanese)`
- `Espanhol (Spanish)`
- `Francês (French)`
- `Alemão (German)`
- `Italiano (Italian)`
- `Coreano (Korean)`
- `Chinês Tradicional (Traditional Chinese)`
- `Chinês Simplificado (Simplified Chinese)`
- `Tailandês (Thai)`
- `Indonésio (Indonesian)`
- `Holandês (Dutch)`
- `Polonês (Polish)`
- `Russo (Russian)`

Graduadoras não são hardcoded. Consulte `list-graders` e preserve exatamente a
grafia já usada em `cards.json`. Uma graduadora nova exige `--allow-new-grader`
e só aparece no site depois de entrar em `ACTIVE_GRADERS` (`site/js/common.js`).

## Exemplo estrutural

```json
{
  "name": "Nome da carta",
  "number": "000/000",
  "full_name": "Nome da carta - Nome da coleção",
  "set_name": "Nome da coleção",
  "year": 2026,
  "rarity": "Rara (★)",
  "pokemon_type": "Colorless (Incolor)",
  "language": "Português (Portuguese)",
  "illustrator_name": "Nome do artista",
  "acquisition_price": null,
  "available_for_trade": false,
  "grading_company": "Graduadora existente",
  "certificate_number": "CERTIFICADO",
  "grading_year": 2026,
  "cert_link": null,
  "image_front_url": "https://exemplo.invalid/frente.jpg",
  "image_back_url": "https://exemplo.invalid/verso.jpg",
  "grade": {
    "centering": null,
    "corners": null,
    "edges": null,
    "surface": null,
    "final": 9.0,
    "description": "Mint"
  },
  "links": {},
  "grader_notes_markdown": null,
  "card_history": null,
  "tcgplayer": null
}
```

Remova URLs de exemplo e substitua todos os placeholders antes do preflight.
