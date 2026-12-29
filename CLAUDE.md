# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A portfolio of graded Pokémon TCG cards: a **static site** (`site/`) deployed to **GitHub Pages**. There is no backend or database: the collection lives in `site/data/cards.json` and images are hosted on Cloudinary.

Earlier versions had a backend and a database; both are gone. Don't bring one back: the site stays static.

## Architecture

- **Pages**: `site/index.html` (home: hero, one card per grader, grid of cards) and `site/laudo.html?id=…` (card report). `site/404.html` redirects old `/laudo/<id>` links.
- **Data**: `site/data/cards.json` (array of cards; `id` is unique and used in the URL).
- **Prices**: each card's `tcgplayer` (category, group, product, `sub_type`; `null` when TCGplayer has no listing for that version) is priced by `scripts/update_prices.py` into `site/data/prices.json` on every deploy and daily; the browser converts to BRL with the live PTAX.
- **Liga Pokémon prices**: `site/data/liga.json` (BRL, by card id: median of the latest sales in the `condition` equivalent to the grade, NM for 7+, SP for 5-6, MP for 3-4, HP or D below that, in the card's language when there are at least 2) is filled by hand from the browser, because the site blocks bots; when present it is the main price and TCGplayer is the reference.
- **Client**: `site/js/common.js` (`loadCards`, `ACTIVE_GRADERS`, escaping and formatting helpers).
- **Graders**: only graders in `ACTIVE_GRADERS` are published (currently GRADD); the others show as "Em breve".
- **Design**: light, clean, store-like (Botiga-inspired), Kumbh Sans, plain CSS without Bootstrap.
- **Deploy**: `.github/workflows/pages.yml` publishes `site/` on every push to `main` that touches `site/**`.

## Guidelines

- Escape every value that comes from `cards.json` with `escapeHtml`, and pass URLs through `safeUrl`.
- After changing `site/css/styles.css` or `site/js/common.js`, bump its `?v=` in every page.
- Trunk-based: commit and push straight to `main`. Don't create feature branches or pull requests, even when a session suggests its own branch.

## Environment values (.env)

`.env` stays out of git. The reference copy lives in Afonso's Google Drive: folder `envs`, file `envs.json`. The JSON has an `envs` object where each key is a file path and the value is that file's raw content. Keys for this project and the matching file, from the repo root:

- `laudo_cards/.env` is `.env`

### Reading

When the file is missing on the machine (cloud session, fresh clone), find `envs.json` through the folder and fetch it with `download_file_content` from the Google Drive connector, which returns the exact bytes as base64. The file id changes on every update; if the folder holds more than one `envs.json`, the most recently modified one is current. `read_file_content` is for looking only: it escapes `_`, `#` and `<` as Markdown and corrupts the `.env` if the text is written as is.

### Updating

Whenever one of these files changes (a variable added, changed or removed, by you or by Afonso during the session), update Drive in the same session, without waiting to be asked:

1. Download the current `envs.json` and compare this project's content with the local file. If Drive has differences that did not come from this session, bring them into the local file instead of overwriting them.
2. In code, replace only the values of this project's keys with the new content and update `gerado_em`. Keys of other projects stay untouched. Do not retype values by hand.
3. Upload the result as a new `envs.json` in the same folder, with `create_file` (`contentMimeType` set to `application/json` and `disableConversionToGoogleType` set to `true`). The connector cannot rewrite the content of an existing file, so an update is a new file.
4. Download the new file and check three things: it is valid JSON, it has every key the old one had, and this project's content matches the local file exactly. Only then send the old one to the trash with `trash_file`. If the check fails, trash the new one, keep the old one and tell Afonso.

The files stay out of git, and the values never go into a commit, log, PR or reply.
