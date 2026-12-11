"""Abre a tela no navegador: os assuntos propostos e o que está em alta na última busca.

  python sistema/tela.py

Fica rodando enquanto a tela estiver em uso. O que a IA grava aparece na tela em poucos segundos.
"""
import json, mimetypes, socket, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assuntos import banco, mudar_status
from comum import CAPAS, DADOS, FICHA, estado_servicos, ler_json

PORTA = 4777
TELA = Path(__file__).resolve().parent / "tela"


def dados() -> dict:
    f = ler_json(FICHA, {}) or {}
    return {
        "perfil": f.get("perfil", ""),
        "assuntos": banco(),
        "busca": ler_json(DADOS / "ultima-busca.json", None),
        "servicos": estado_servicos(),
    }


class Tela(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _enviar(self, corpo: bytes, tipo: str, codigo: int = 200):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _json(self, obj, codigo=200):
        self._enviar(json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8", codigo)

    def do_GET(self):
        caminho = self.path.split("?")[0]
        if caminho == "/":
            return self._enviar((TELA / "index.html").read_bytes(), "text/html; charset=utf-8")
        if caminho == "/api/dados":
            return self._json(dados())
        if caminho.startswith("/capas/"):
            arq = (CAPAS / Path(caminho[7:]).name)
            if arq.exists():
                return self._enviar(arq.read_bytes(), mimetypes.guess_type(arq.name)[0] or "image/jpeg")
        self._enviar(b"", "text/plain", 404)

    def do_POST(self):
        if self.path == "/api/status":
            n = int(self.headers.get("Content-Length") or 0)
            corpo = json.loads(self.rfile.read(n) or b"{}")
            try:
                return self._json(mudar_status(int(corpo["id"]), corpo["status"], corpo.get("motivo", "")))
            except (ValueError, KeyError) as e:
                return self._json({"erro": str(e)}, 400)
        self._enviar(b"", "text/plain", 404)


def em_uso(porta: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", porta)) == 0


def main():
    url = f"http://localhost:{PORTA}"
    if em_uso(PORTA):
        print(f"A tela já está aberta em {url}")
        webbrowser.open(url)
        return
    servidor = ThreadingHTTPServer(("127.0.0.1", PORTA), Tela)
    print(f"Tela em {url} (feche esta janela ou pare o comando para desligar)", flush=True)
    if "--sem-navegador" not in sys.argv:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
