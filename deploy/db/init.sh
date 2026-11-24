#!/bin/sh
# Executado pelo Postgres apenas na primeira inicialização (volume vazio).
# Para reaplicar o schema depois: docker compose exec db sh /docker-entrypoint-initdb.d/init.sh
set -eu
psql -v ON_ERROR_STOP=1 -U postgres -d laudo \
  -v authenticator_password="$AUTHENTICATOR_PASSWORD" \
  -v jwt_secret="$JWT_SECRET" \
  -v admin_email="$ADMIN_EMAIL" \
  -v admin_password="$ADMIN_PASSWORD" \
  -f /schema/schema.sql
