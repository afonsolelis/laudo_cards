"""Upload de imagens das cartas. Só a biblioteca padrão do Python.

POST /upload com o arquivo no corpo, Content-Type image/* e
Authorization: Bearer <JWT de admin emitido por /rpc/login>.
Responde {"url": "<PUBLIC_URL>/img/<arquivo>"}.
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SECRET = os.environ["JWT_SECRET"].encode()
PUBLIC_URL = os.environ["PUBLIC_URL"].rstrip("/")
ORIGINS = {o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()}
IMG_DIR = "/data/img"
MAX_BYTES = 10 * 1024 * 1024
TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/gif": "gif",
    "image/avif": "avif",
}


def b64url_decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def is_admin(header):
    if not header.startswith("Bearer "):
        return False
    try:
        head, payload, sig = header[7:].split(".")
        expected = hmac.new(SECRET, f"{head}.{payload}".encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(expected, b64url_decode(sig)):
            return False
        if json.loads(b64url_decode(head)).get("alg") != "HS256":
            return False
        claims = json.loads(b64url_decode(payload))
        return claims.get("role") == "admin" and claims.get("exp", 0) > time.time()
    except (ValueError, json.JSONDecodeError):
        return False


class Handler(BaseHTTPRequestHandler):
    def cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def do_POST(self):
        if self.path != "/upload":
            return self.reply(404, {"message": "Não encontrado"})
        if not is_admin(self.headers.get("Authorization", "")):
            return self.reply(401, {"message": "Sem permissão"})
        ext = TYPES.get(self.headers.get("Content-Type", "").split(";")[0].strip().lower())
        if not ext:
            return self.reply(415, {"message": "Formato de imagem não suportado"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= MAX_BYTES:
            return self.reply(413, {"message": "Imagem vazia ou maior que 10 MB"})
        name = f"{secrets.token_hex(16)}.{ext}"
        with open(os.path.join(IMG_DIR, name), "wb") as f:
            f.write(self.rfile.read(length))
        self.reply(201, {"url": f"{PUBLIC_URL}/img/{name}"})


if __name__ == "__main__":
    os.makedirs(IMG_DIR, exist_ok=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
