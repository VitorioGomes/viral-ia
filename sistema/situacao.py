"""Mostra o que já está pronto: programas, chaves, ficha, assuntos e a última busca.

  python sistema/situacao.py
"""
import importlib.util, sys

from comum import ASSUNTOS, DADOS, FICHA, chaves, estado_servicos, ler_json


def main():
    ok = lambda b: "ok" if b else "FALTA"
    print(f"Python {sys.version.split()[0]}: {ok(sys.version_info >= (3, 10))}")
    for mod, nome in (("faster_whisper", "faster-whisper (transcrição)"), ("yt_dlp", "yt-dlp (baixar vídeo)")):
        print(f"{nome}: {ok(importlib.util.find_spec(mod))}")
    k, est = chaves(), estado_servicos()
    for s, rotulo in (("scrapecreators", "ScrapeCreators"), ("apify", "Apify")):
        e = est.get(s) or {}
        extra = ""
        if e.get("creditos") is not None:
            extra = f", {e['creditos']} créditos na última busca"
        if e.get("bloqueado_ate"):
            extra = f", sem crédito até {e['bloqueado_ate']}"
        print(f"{rotulo}: {'chave ok' if s in k else 'sem chave'}{extra}")
    f = ler_json(FICHA, None)
    if f:
        print(f"Ficha: @{f.get('perfil', '').lstrip('@')}, {len(f.get('criadores', []))} criadores, "
              f"{len(f.get('palavras', {}).get('pt', []))} palavras em português e {len(f.get('palavras', {}).get('en', []))} em inglês")
    else:
        print("Ficha: ainda não existe")
    a = ler_json(ASSUNTOS, [])
    if a:
        conta = {}
        for x in a:
            conta[x["status"]] = conta.get(x["status"], 0) + 1
        print("Assuntos: " + ", ".join(f"{n} {s.lower()}{'s' if n > 1 else ''}" for s, n in conta.items()))
    else:
        print("Assuntos: nenhum")
    u = ler_json(DADOS / "ultima-busca.json", None)
    print(f"Última busca: {u['modo']} em {u['quando'].replace('T', ' ')}, {len(u['videos'])} vídeos" if u else "Última busca: nenhuma")


if __name__ == "__main__":
    main()
