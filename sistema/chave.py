"""Grava a chave de um serviço no .env, que não vai para o repositório.

  python sistema/chave.py scrapecreators CHAVE
  python sistema/chave.py apify TOKEN

Confere a chave antes de gravar, com uma chamada que não gasta crédito quando possível.
"""
import json, sys, urllib.error, urllib.request

from comum import CHAVES, anotar_servico, gravar_chave


def conferir(servico: str, valor: str) -> str:
    if servico == "apify":
        req = urllib.request.Request("https://api.apify.com/v2/users/me", headers={"Authorization": f"Bearer {valor}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r).get("data", {})
            return f"conta {d.get('username', '')}, plano {((d.get('plan') or {}).get('id') or '?')}"
        except urllib.error.HTTPError as e:
            raise SystemExit(f"O Apify recusou o token (HTTP {e.code}). Confira se copiou o token inteiro.")
    req = urllib.request.Request("https://api.scrapecreators.com/v1/credit-balance", headers={"x-api-key": valor})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        if d.get("creditCount") is not None:
            anotar_servico("scrapecreators", creditos=d["creditCount"])
        return f"{d.get('creditCount', '?')} créditos"
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise SystemExit(f"O ScrapeCreators recusou a chave (HTTP {e.code}). Confira se copiou a chave inteira.")
        return "chave gravada; o saldo aparece na primeira busca"


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHAVES:
        raise SystemExit(__doc__)
    servico, valor = sys.argv[1], sys.argv[2].strip()
    info = conferir(servico, valor)
    gravar_chave(servico, valor)
    print(f"{servico}: ok ({info})")


if __name__ == "__main__":
    main()
