# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A portfolio of graded Pokémon TCG cards: a **static site** (`site/`) on **GitHub Pages** that talks to a **PostgREST** API running on a Hostinger VPS (`deploy/`).

Supabase, FastAPI, MongoDB and Railway have all been removed. Don't bring them back.

## Architecture

- **Pages**: `site/index.html` (gallery with one filter button per grader), `site/laudo.html?id=…`, `site/admin.html` (CRUD), `site/login.html`.
- **Client**: `site/js/api.js` exports `db` (`PostgrestClient`, same query syntax as supabase-js), `getSession`, `signIn`, `signOut` and `uploadImage`. The JWT lives in `localStorage`. `API_URL` switches to `http://localhost:8080` when the site runs on localhost.
- **Server** (`deploy/docker-compose.yml`): Postgres 16, PostgREST v16 (`api` schema), Caddy (HTTPS, `/img/*` static files, `/upload`), and `deploy/upload/upload.py` (stdlib-only Python that validates the admin JWT and writes the file to the `images` volume).
- **Database** (`deploy/db/schema.sql`, idempotent): roles `anon` (read) / `admin` (write) / `authenticator`; tables `api.graders` and `api.cards`; `api.login` signs an HS256 JWT in SQL using the secret in `auth.config`. Admin users live in `auth.users` (bcrypt).
- **Graders**: ARS, GBA, PSA and GRADD (seeded). `cards.grading_company` is a FK to `graders.name`.

## Guidelines

- Escape every value that comes from the database with `escapeHtml`, and pass URLs through `safeUrl`.
- After changing `site/css/styles.css`, bump `?v=` in every page.
- Schema changes go in `deploy/db/schema.sql` and must stay idempotent.
- `deploy/.env` holds secrets and is never committed.
