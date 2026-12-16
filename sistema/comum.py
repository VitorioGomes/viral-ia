"""O que todos os comandos usam: pastas, chaves, ficha e os números que ficam guardados."""
import json, re, sys, threading
from datetime import date
from pathlib import Path

# Windows abre o terminal em outra codificação: sem isto, acento vira erro.
for fluxo in (sys.stdout, sys.stderr):
    try:
        fluxo.reconfigure(encoding="utf-8")
    except Exception:
        pass

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
FICHA = DADOS / "ficha.json"
ASSUNTOS = DADOS / "assuntos.json"
BUSCAS = DADOS / "buscas"
CAPAS = DADOS / "capas"
SERVICOS = DADOS / "servicos.json"
ENV = RAIZ / ".env"

CHAVES = {"scrapecreators": "SCRAPECREATORS_API_KEY", "apify": "APIFY_TOKEN"}


def ler_json(arq: Path, padrao):
    if not arq.exists():
        return padrao
    return json.loads(arq.read_text(encoding="utf-8"))


def gravar_json(arq: Path, dados) -> None:
    arq.parent.mkdir(parents=True, exist_ok=True)
    tmp = arq.with_suffix(arq.suffix + ".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(arq)


def chaves() -> dict:
    """Os serviços que têm chave no .env, na ordem em que são usados."""
    valores = {}
    if ENV.exists():
        for linha in ENV.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                valores[k.strip()] = v.strip().strip('"').strip("'")
    return {s: valores[n] for s, n in CHAVES.items() if valores.get(n)}


def gravar_chave(servico: str, valor: str) -> None:
    nome = CHAVES[servico]
    linhas = ENV.read_text(encoding="utf-8").splitlines() if ENV.exists() else []
    linhas = [l for l in linhas if not l.startswith(nome + "=")] + [f"{nome}={valor.strip()}"]
    ENV.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def ficha() -> dict:
    f = ler_json(FICHA, None)
    if not f:
        raise SystemExit("Ainda não existe a ficha do perfil (dados/ficha.json). Monte a ficha antes de buscar.")
    return f


def estado_servicos() -> dict:
    """Créditos e bloqueios de cada serviço, como a última busca deixou."""
    return ler_json(SERVICOS, {})


_trava = threading.Lock()


def anotar_servico(servico: str, **campos) -> None:
    with _trava:  # a busca lê várias palavras ao mesmo tempo
        est = estado_servicos()
        est.setdefault(servico, {}).update(campos, atualizado=date.today().isoformat())
        gravar_json(SERVICOS, est)


def id_seguro(texto: str) -> str:
    return re.sub(r"[^\w-]+", "-", str(texto)).strip("-")[:80]


def ultima(modo: str) -> str | None:
    """O dia da última busca desse modo, pelo nome da pasta dela."""
    dias = sorted(p.name[:10] for p in BUSCAS.glob(f"*-{modo}") if p.is_dir())
    return dias[-1] if dias else None


def dias_desde(dia: str | None) -> int | None:
    return (date.today() - date.fromisoformat(dia)).days if dia else None
