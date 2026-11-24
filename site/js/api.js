// Cliente da API (PostgREST na Hostinger, ver deploy/).
// `db` tem a mesma sintaxe de consulta do supabase-js: db.from('cards').select('*')...
import { PostgrestClient } from 'https://cdn.jsdelivr.net/npm/@supabase/postgrest-js@2.117.3/+esm';

const LOCAL = ['localhost', '127.0.0.1'].includes(location.hostname);
export const API_URL = LOCAL ? 'http://localhost:8080' : 'https://API_DOMAIN_AQUI';

const TOKEN_KEY = 'laudo_token';

function readToken() {
  try {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) return null;
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    if (payload.exp * 1000 > Date.now()) return token;
    localStorage.removeItem(TOKEN_KEY);
  } catch { /* storage indisponível ou token inválido */ }
  return null;
}

const token = readToken();

export const db = new PostgrestClient(API_URL, {
  headers: token ? { Authorization: `Bearer ${token}` } : {},
});

// Mantém a assinatura antiga: retorna algo truthy quando há admin logado.
export async function getSession() {
  return token ? { token } : null;
}

export async function signIn(email, password) {
  const { data, error } = await db.rpc('login', { email, password });
  if (error) return { error };
  localStorage.setItem(TOKEN_KEY, data.token);
  return { error: null };
}

export async function signOut() {
  try { localStorage.removeItem(TOKEN_KEY); } catch { /* ignora */ }
}

export async function uploadImage(file) {
  const res = await fetch(`${API_URL}/upload`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': file.type },
    body: file,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error('Erro no upload da imagem: ' + (body.message || res.status));
  return body.url;
}
