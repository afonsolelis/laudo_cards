# Diagramas UML de Modelagem (Mermaid)

Este documento centraliza a arquitetura visual do Laudo Cards para facilitar o entendimento técnico e onboarding de novos engenheiros.

O site é estático e não tem backend nem banco de dados: o acervo é o arquivo `site/data/cards.json`, versionado no repositório e publicado pelo GitHub Pages.

## 1. UML de Classes (Domínio de Dados)

Cada elemento do array em `cards.json` é um `Card`:

```mermaid
classDiagram
    class Card {
        +String id
        +String name
        +String full_name
        +String set_name
        +String number
        +Integer year
        +Optional~String~ rarity
        +Optional~String~ pokemon_type
        +Optional~String~ language
        +Optional~String~ illustrator_name
        +String grading_company
        +String certificate_number
        +Optional~Integer~ grading_year
        +Optional~String~ cert_link
        +Optional~String~ image_front_url
        +Optional~String~ image_back_url
        +Optional~Float~ acquisition_price
        +Optional~String~ added_date
        +Boolean available_for_trade
        +Optional~String~ grader_notes_markdown
        +Optional~String~ card_history
        +String created_at
    }

    class Grade {
        +Optional~Float~ final
        +Optional~Float~ centering
        +Optional~Float~ corners
        +Optional~Float~ edges
        +Optional~Float~ surface
        +Optional~String~ description
        +Optional~Integer~ stars
    }

    class Links {
        +Optional~String~ tcg_player
        +Optional~String~ price_charting
        +Optional~String~ liga_pokemon
        +Optional~String~ myp_cards
        +Optional~String~ ebay
    }

    class TcgplayerRef {
        +Integer category_id
        +Integer group_id
        +Integer product_id
        +String sub_type
        +Optional~String~ reference
        +Optional~String~ note
    }

    Card "1" *-- "1" Grade : contains
    Card "1" *-- "1" Links : contains
    Card "1" *-- "0..1" TcgplayerRef : tcgplayer
```

`id` é único e vira parte da URL do laudo (`laudo.html?id=<id>`). `tcgplayer` é `null` quando o TCGplayer não tem anúncio para aquela versão da carta.

## 2. UML de Sequência: Exibição de um Laudo

Tudo acontece no navegador, a partir dos arquivos publicados.

```mermaid
sequenceDiagram
    actor Visitante
    participant Page as laudo.html (common.js)
    participant Pages as GitHub Pages
    participant BCB as Banco Central (PTAX)

    Visitante->>Page: Abre laudo.html?id=<id>
    Page->>Pages: GET data/cards.json
    Pages-->>Page: Acervo
    Page->>Page: Localiza a carta pelo id e renderiza o laudo
    Page->>Pages: GET data/prices.json e data/graded.json
    Pages-->>Page: Preços em dólar
    Page->>BCB: GET cotação PTAX do dia
    BCB-->>Page: PTAX de venda
    Page-->>Visitante: Laudo com preços convertidos para reais
```

Se a consulta da PTAX falhar, a página usa a última cotação salva em `prices.json`.

## 3. UML de Sequência: Cadastro de Carta e Publicação

```mermaid
sequenceDiagram
    actor Dono
    participant Script as card_admin.py
    participant Cloudinary as Cloudinary API
    participant Repo as Repositório (main)
    participant CI as GitHub Actions
    participant Pages as GitHub Pages

    Dono->>Script: create --input carta.json (+ fotos)
    Script->>Script: Valida o payload e procura duplicata
    Script->>Cloudinary: upload(frente), upload(verso)
    Cloudinary-->>Script: image_front_url, image_back_url
    Script->>Repo: Acrescenta a carta em site/data/cards.json
    Dono->>Repo: git push (main)
    Repo->>CI: Dispara o workflow pages.yml
    CI->>CI: update_prices.py e update_graded.py
    CI->>Pages: Publica a pasta site/
```

O mesmo workflow roda todo dia para atualizar os preços, mesmo sem push.
