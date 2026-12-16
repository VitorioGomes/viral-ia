"""Prepara a pasta da pessoa, uma vez. Rode da pasta em que a IA foi aberta:

  python viral-ia/sistema/comecar.py

- deixa um aviso no CLAUDE.md, no AGENTS.md e no GEMINI.md da pasta, para a IA achar o Viral IA na próxima conversa.
  Se o arquivo já existe, só acrescenta no fim; não apaga nada;
- se a pasta está num repositório Git, tira o viral-ia/ do backup dela (ele é um clone, com repositório próprio).

Pode rodar de novo: o que já está feito não se repete.
"""
from pathlib import Path

from comum import DADOS, RAIZ, gravar_json
from pasta import PORTAS, roteiro


def secao(caminho: str) -> str:
    return ("## Viral IA: assuntos para vídeo\n\n"
            "Quando a pessoa pedir assunto, ideia do que postar, o que está viralizando, o roteiro de um assunto escolhido, ou para abrir a tela dos assuntos, "
            f"leia `{caminho}/skill/VIRAL.md` e siga aquele roteiro.\n")


def avisos(aberta: Path, caminho: str) -> list[str]:
    feito, marca = [], f"{caminho}/skill/VIRAL.md"
    existem = [n for n in PORTAS if (aberta / n).exists()]
    for nome in existem or PORTAS:
        arq = aberta / nome
        atual = arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""
        if marca in atual:
            continue
        with arq.open("a", encoding="utf-8", newline="") as f:
            f.write(("" if not atual else "\n" if atual.endswith("\n") else "\n\n") + secao(caminho))
        feito.append(f"{nome} ({'seção nova no fim, o resto ficou como estava' if atual else 'criado'})")
    return feito


def fora_do_backup() -> str | None:
    """O .gitignore do repositório em que a pasta está. Sem isso, o Git dela veria um repositório dentro do outro."""
    raiz = next((d for d in RAIZ.parents if (d / ".git").exists()), None)
    if not raiz:
        return None
    linha = f"/{RAIZ.relative_to(raiz).as_posix()}/"
    gi = raiz / ".gitignore"
    atual = gi.read_text(encoding="utf-8", errors="replace") if gi.exists() else ""
    if linha in {l.strip() for l in atual.splitlines()}:
        return None
    with gi.open("a", encoding="utf-8", newline="") as f:
        f.write(("" if not atual or atual.endswith("\n") else "\n") + f"# Viral IA: clone com repositório próprio\n{linha}\n")
    return f".gitignore de {raiz.name}/"


def main():
    aberta = Path.cwd().resolve()
    if aberta == RAIZ or aberta not in RAIZ.parents:
        aberta = RAIZ if aberta == RAIZ else RAIZ.parent
    gravar_json(DADOS / "pasta.json", {"pasta": str(aberta)})
    feito = []
    if aberta != RAIZ:
        feito = avisos(aberta, RAIZ.relative_to(aberta).as_posix())
        gi = fora_do_backup()
        feito += [gi] if gi else []
    print("Pasta pronta." + (" Mexi em: " + "; ".join(feito) + "." if feito else " Já estava tudo no lugar."))
    r = roteiro()
    print("Roteiro: " + ("quem escreve é o editor de vídeo que já está aqui." if r["dono"] == "editor" else "quem escreve é o Viral IA."))


if __name__ == "__main__":
    main()
