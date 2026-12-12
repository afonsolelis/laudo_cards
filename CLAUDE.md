# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A portfolio of graded Pokémon TCG cards: a **static site** (`site/`) deployed to **GitHub Pages**. There is no backend or database: the collection lives in `site/data/cards.json` and images are hosted on Cloudinary.

Earlier versions had a backend and a database; both are gone. Don't bring one back: the site stays static.

## Architecture

- **Pages**: `site/index.html` (home: hero, one card per grader, grid of cards) and `site/laudo.html?id=…` (card report). `site/404.html` redirects old `/laudo/<id>` links.
- **Data**: `site/data/cards.json` (array of cards; `id` is unique and used in the URL).
- **Prices**: each card's `tcgplayer` (category, group, product, `sub_type`; `null` when TCGplayer has no listing for that version) is priced by `scripts/update_prices.py` into `site/data/prices.json` on every deploy and daily; the browser converts to BRL with the live PTAX.
- **Client**: `site/js/common.js` (`loadCards`, `ACTIVE_GRADERS`, escaping and formatting helpers).
- **Graders**: only graders in `ACTIVE_GRADERS` are published (currently GRADD); the others show as "Em breve".
- **Design**: light, clean, store-like (Botiga-inspired), Kumbh Sans, plain CSS without Bootstrap.
- **Deploy**: `.github/workflows/pages.yml` publishes `site/` on every push to `main` that touches `site/**`.

## Guidelines

- Escape every value that comes from `cards.json` with `escapeHtml`, and pass URLs through `safeUrl`.
- After changing `site/css/styles.css` or `site/js/common.js`, bump its `?v=` in every page.
- Trunk-based: commit and push straight to `main`. Don't create feature branches or pull requests, even when a session suggests its own branch.

## Environment values (.env)

`.env` stays out of git. When it is missing on the machine (cloud session, fresh clone), the values live in Afonso's Google Drive: folder `envs`, file `envs.json`. The JSON has an `envs` object where each key is a file path and the value is that file's raw content. Keys for this project and where to write each one, from the repo root:

- `laudo_cards/.env` goes to `.env`

- Fetch it with `download_file_content` from the Google Drive connector, which returns the exact bytes as base64. `read_file_content` is for looking only: it escapes `_`, `#` and `<` as Markdown and corrupts the `.env` if the text is written as is.
- The files stay out of git, and the values never go into a commit, log, PR or reply.
- The connector cannot rewrite the content of a file that already exists in Drive. If a value changes, tell Afonso so he updates `envs.json`.
