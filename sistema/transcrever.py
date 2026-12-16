"""Transcreve os vídeos escolhidos da última busca, no próprio computador, sem gastar crédito.

  python sistema/transcrever.py ID [ID ...]

ID é o código do vídeo que aparece no link (o do Reel, ou o número do vídeo do TikTok).
Grava dados/transcricoes/REDE-ID.txt e mostra o texto. Rode no mesmo dia da busca: o link do vídeo expira.
Usa a placa de vídeo se houver; sem ela, um modelo menor, que roda no processador.
"""
import json, subprocess, sys, tempfile, urllib.request
from pathlib import Path

from comum import ASSUNTOS, BUSCAS, DADOS, ler_json

PASTA = DADOS / "transcricoes"
QUADROS = DADOS / "quadros"


def videos_das_buscas() -> dict:
    """id -> vídeo, da busca mais nova para a mais velha, e por fim os que estão no banco de assuntos."""
    saida = {}
    for pasta in sorted(BUSCAS.glob("*"), reverse=True):
        for v in ler_json(pasta / "videos.json", []):
            saida.setdefault(v["id"], v)
    for a in ler_json(ASSUNTOS, []):
        o = a.get("origem") or {}
        if o.get("id"):
            saida.setdefault(o["id"], o)
    return saida


def baixar(v: dict, destino: Path) -> bool:
    if v.get("video_url"):
        try:
            req = urllib.request.Request(v["video_url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                destino.write_bytes(r.read())
            return True
        except Exception:
            pass
    # Sem link direto (ou expirado): o yt-dlp baixa pela página do vídeo.
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "-f", "mp4/best", "-o", str(destino), v["link"]],
                       capture_output=True, text=True)
    return r.returncode == 0 and destino.exists()


def falado(partes) -> bool:
    """Música vira "letra" no Whisper, e confiante. O que separa é o ritmo: medido em 2026-12-16, quem fala
    passa de 2,5 palavras por segundo e música fica entre 1 e 2."""
    voz = sum(p.end - p.start for p in partes)
    palavras = sum(len(p.text.split()) for p in partes)
    return palavras >= 12 and palavras / (voz or 1) >= 2.3


def quadros(mp4: Path, nome: str) -> list[str]:
    """4 quadros do vídeo, para ler o texto que aparece na tela quando quase não há fala."""
    import av
    QUADROS.mkdir(parents=True, exist_ok=True)
    saida = []
    with av.open(str(mp4)) as c:
        s = c.streams.video[0]
        dur = float(c.duration or 0) / av.time_base
        for n, frac in enumerate((0.1, 0.35, 0.6, 0.85), 1):
            c.seek(int(dur * frac / s.time_base), stream=s)
            for f in c.decode(s):
                arq = QUADROS / f"{nome}-{n}.jpg"
                f.to_image().save(arq, quality=80)
                saida.append(str(arq.relative_to(DADOS.parent)))
                break
    return saida


def modelo():
    from faster_whisper import WhisperModel
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
    except Exception:
        pass
    return WhisperModel("small", device="cpu", compute_type="int8")


def main():
    ids = [i.strip() for i in sys.argv[1:] if i.strip()]
    if not ids:
        raise SystemExit("Diga os códigos dos vídeos: python sistema/transcrever.py ID [ID ...]")
    videos = videos_das_buscas()
    PASTA.mkdir(parents=True, exist_ok=True)
    m = None
    for i in ids:
        v = videos.get(i)
        if not v:
            print(f"== {i}\n(não está em nenhuma busca)\n")
            continue
        txt = PASTA / f"{v['rede']}-{i}.txt"
        if not txt.exists():
            with tempfile.TemporaryDirectory() as tmp:
                mp4 = Path(tmp) / "video.mp4"
                if not baixar(v, mp4):
                    print(f"== {i}\n(não deu para baixar: o vídeo pode ter saído do ar ou ser carrossel)\n")
                    continue
                if m is None:
                    print("Carregando o modelo de transcrição (na primeira vez ele é baixado)...", flush=True)
                    m = modelo()
                partes, info = m.transcribe(str(mp4), vad_filter=True)
                partes = list(partes)
                texto = " ".join(p.text.strip() for p in partes).strip()
                fotos = ", ".join(quadros(mp4, f"{v['rede']}-{i}"))
                if falado(partes):
                    texto += f"\n(Quadros do vídeo, se precisar: {fotos})"
                else:
                    texto = (f"(Parece música ou texto na tela, sem narração. Leia os quadros: {fotos})"
                             + (f"\nO que se ouviu: {texto}" if texto else ""))
            txt.write_text(texto, encoding="utf-8")
        print(f"== {i} (@{v['criador']}, {v['link']})\n{txt.read_text(encoding='utf-8')}\n", flush=True)


if __name__ == "__main__":
    main()
