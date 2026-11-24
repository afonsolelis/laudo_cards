-- Laudo Cards — schema para PostgREST. Idempotente.
-- Rodado por init.sh com as variáveis psql: authenticator_password, jwt_secret,
-- admin_email, admin_password.
--
-- Papéis: anon (leitura pública), admin (escrita; vem do JWT emitido por api.login),
-- authenticator (usuário de conexão do PostgREST, troca para anon/admin).

create extension if not exists pgcrypto;

do $$
begin
  if not exists (select from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select from pg_roles where rolname = 'admin') then create role admin nologin; end if;
  if not exists (select from pg_roles where rolname = 'authenticator') then
    create role authenticator login noinherit;
  end if;
end $$;

alter role authenticator password :'authenticator_password';
grant anon, admin to authenticator;

create schema if not exists api;
create schema if not exists auth;
revoke all on schema auth from public;

-- Autenticação ----------------------------------------------------------------

create table if not exists auth.config (
  id boolean primary key default true check (id),
  jwt_secret text not null check (length(jwt_secret) >= 32)
);
insert into auth.config (jwt_secret) values (:'jwt_secret')
on conflict (id) do update set jwt_secret = excluded.jwt_secret;

create table if not exists auth.users (
  email text primary key check (email = lower(email)),
  pass text not null
);
insert into auth.users (email, pass)
values (lower(:'admin_email'), crypt(:'admin_password', gen_salt('bf', 10)))
on conflict (email) do nothing;

create or replace function auth.url_encode(data bytea) returns text
language sql immutable as $$
  select translate(encode(data, 'base64'), E'+/=\n', '-_');
$$;

create or replace function auth.sign(payload json) returns text
language sql stable as $$
  with t as (
    select auth.url_encode(convert_to('{"alg":"HS256","typ":"JWT"}', 'utf8'))
      || '.' || auth.url_encode(convert_to(payload::text, 'utf8')) as data
  )
  select t.data || '.' || auth.url_encode(
    public.hmac(t.data, (select jwt_secret from auth.config), 'sha256'))
  from t;
$$;

-- POST /rpc/login {"email": "...", "password": "..."} → {"token": "...", "exp": ...}
create or replace function api.login(email text, password text) returns json
language plpgsql security definer set search_path = pg_catalog
as $$
declare
  hash text;
  expires int := extract(epoch from now())::int + 7 * 24 * 3600;
begin
  select u.pass into hash from auth.users u where u.email = lower(login.email);
  if hash is null or hash <> public.crypt(login.password, hash) then
    perform pg_sleep(1);  -- freia tentativas de força bruta
    raise insufficient_privilege using message = 'Usuário ou senha incorretos';
  end if;
  return json_build_object(
    'token', auth.sign(json_build_object(
      'role', 'admin', 'email', lower(login.email), 'exp', expires)),
    'exp', expires);
end $$;

revoke all on function api.login(text, text) from public;
grant execute on function api.login(text, text) to anon;

-- Graduadoras -------------------------------------------------------------------

create table if not exists api.graders (
  id uuid primary key default gen_random_uuid(),
  name text not null unique check (length(trim(name)) > 0),
  created_at timestamptz not null default now()
);

-- A ordem de created_at define a ordem dos botões na home.
insert into api.graders (name, created_at) values
  ('ARS',   now()),
  ('GBA',   now() + interval '1 second'),
  ('PSA',   now() + interval '2 seconds'),
  ('GRADD', now() + interval '3 seconds')
on conflict (name) do nothing;

-- Cartas ------------------------------------------------------------------------

create table if not exists api.cards (
  id text primary key default replace(gen_random_uuid()::text, '-', ''),

  name text not null,
  number text not null,
  full_name text not null,
  set_name text not null,
  year int not null,
  rarity text not null,
  pokemon_type text not null,
  language text not null,
  illustrator_name text not null,

  acquisition_price numeric(12, 2) check (acquisition_price >= 0),
  added_date date default current_date,
  available_for_trade boolean not null default false,

  grading_company text not null
    references api.graders (name) on update cascade on delete restrict,
  certificate_number text not null,
  grading_year int not null,
  cert_link text,

  image_front_url text,
  image_back_url text,

  -- { final, description, centering?, corners?, edges?, surface? }
  grade jsonb not null check (
    jsonb_typeof(grade -> 'final') = 'number'
    and jsonb_typeof(grade -> 'description') = 'string'
  ),
  -- { tcg_player?, price_charting?, liga_pokemon?, myp_cards?, ebay? }
  links jsonb not null default '{}'::jsonb,

  history_markdown text,
  grader_notes_markdown text,
  card_history text,

  created_at timestamptz not null default now()
);

create index if not exists cards_created_at_idx on api.cards (created_at);

-- Permissões --------------------------------------------------------------------

grant usage on schema api to anon, admin;
grant select on api.graders, api.cards to anon, admin;
grant insert, update, delete on api.graders, api.cards to admin;

-- PostgREST recarrega o schema cache
notify pgrst, 'reload schema';
