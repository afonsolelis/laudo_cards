# Laudo Cards 🎴

Portfólio digital de cartas Pokémon TCG graduadas: galeria pública, laudo por carta (subgrades, certificado, links de mercado) e painel administrativo.

## Stack

- **Site estático** (`site/`): HTML, Bootstrap 5.3 e JavaScript em módulos, publicado no **GitHub Pages**.
- **API** (`deploy/`, numa VPS da Hostinger): Postgres 16 + **PostgREST** + um serviço de upload de imagens, atrás do **Caddy** (HTTPS automático), tudo via `docker compose`.

## Graduadoras

ARS · GBA · PSA · GRADD. Na home, cada graduadora vira um botão de filtro com a contagem de cartas. Para incluir outra, cadastre pelo painel admin.

## API

| Rota | Quem | O quê |
|---|---|---|
| `GET /cards`, `GET /graders` | público | leitura (sintaxe PostgREST) |
| `POST /rpc/login` | público | `{email, password}` → JWT de admin (7 dias) |
| `POST/PATCH/DELETE /cards`, `/graders` | admin | escrita |
| `POST /upload` | admin | corpo = imagem; responde `{url}` |
| `GET /img/<arquivo>` | público | imagens das cartas |

## Deploy na VPS

```bash
cd deploy
cp .env.example .env   # preencha domínio, senhas (openssl rand -hex 32) e o admin
docker compose up -d
```

O DNS do domínio em `API_DOMAIN` precisa apontar para a VPS antes de subir, para o Caddy emitir o certificado. Depois, ajuste `API_URL` em `site/js/api.js`.

O schema (`deploy/db/schema.sql`) roda sozinho na primeira inicialização. Para reaplicar depois de alterá-lo:

```bash
docker compose exec db sh /docker-entrypoint-initdb.d/init.sh
```

Backup: `docker compose exec db pg_dump -U postgres laudo > backup.sql` (imagens ficam no volume `laudo-cards_images`).

## Rodando localmente

```bash
# API em http://localhost:8080 (.env com API_DOMAIN=:80, HTTP_PORT=8080, PUBLIC_URL=http://localhost:8080)
cd deploy && docker compose up -d
# Site em http://localhost:8000 (aponta para a API local automaticamente)
python3 -m http.server -d site 8000
```
