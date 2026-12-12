---
name: estrutura-paginas
description: Mantém a estrutura visual da home e dos laudos do Laudo Cards. Use ao alterar layout, seções ou apresentação em site/index.html e site/laudo.html; não use para cadastrar uma carta.
---

# Estrutura visual do site

O site é estático (`site/`, publicado no GitHub Pages), sem backend nem banco de
dados. As páginas são renderizadas no navegador a partir de
`site/data/cards.json`; todas as cartas compartilham as mesmas duas páginas e
não existem páginas HTML individuais por carta.

## Limite desta skill

- Para adicionar uma carta, use `pericia-template`, que encaminha para a skill
  canônica `.agents/skills/adicionar-carta/SKILL.md`.
- Para alterar a home, edite `site/index.html`.
- Para alterar o laudo individual, edite `site/laudo.html`.
- Estilos ficam em `site/css/styles.css` e os helpers compartilhados em
  `site/js/common.js`.

Uma alteração visual deve funcionar para todas as cartas do acervo, inclusive
as que têm campos opcionais nulos.

## Estrutura atual

### Home (`index.html`)

- Cabeçalho com navegação e menu "Graduadoras"
- Seção "Graduadoras": um card por graduadora; as que não estão em
  `ACTIVE_GRADERS` aparecem como "Em breve"
- Uma seção "Coleção <graduadora>" por graduadora publicada, com a grade de
  cartas (foto, identificação, nota e preço)
- Nota sobre a origem dos preços e rodapé

### Laudo (`laudo.html?id=<id>`)

- Cabeçalho, trilha de navegação e nome da carta
- Galeria com as fotos que existirem e ampliação em `<dialog>`
- Resumo com nota em destaque, preço do TCGplayer e preço da carta graduada
- Ficha técnica, certificado e link oficial condicional
- Links de mercado condicionais
- Barras das subnotas, observações técnicas e histórico condicionais

## Regras

- Escape todo valor vindo de `cards.json` com `escapeHtml` e passe URLs por
  `safeUrl`.
- Proteja campos opcionais com condicionais; não renderize botões vazios,
  imagens quebradas ou blocos sem conteúdo.
- Mantenha links externos com `target="_blank"` e
  `rel="noopener noreferrer"`.
- Mantenha textos alternativos significativos, navegação por teclado e rótulos
  acessíveis.
- Reuse os tokens e componentes de `site/css/styles.css` (CSS próprio, sem
  Bootstrap, fonte Kumbh Sans).
- Depois de alterar `site/css/styles.css` ou `site/js/common.js`, atualize o
  `?v=` correspondente em todas as páginas.
- Mudanças no formato de `cards.json` exigem atualização coordenada das duas
  páginas, de `scripts/update_prices.py` e da referência da skill de cadastro.

## Verificação

Ao concluir uma mudança visual:

1. Sirva o site com `python3 -m http.server -d site 8000`.
2. Abra uma carta completa e uma carta com campos opcionais nulos.
3. Verifique home e laudo em viewport móvel e desktop, sem erros no console.
