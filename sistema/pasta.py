"""A pasta em que a pessoa trabalha: onde fica o aviso para a IA e quem escreve o roteiro.

O Viral IA é um clone numa subpasta (viral-ia/). A pasta de cima é a da pessoa: vazia, a das notas dela ou a de um
editor de vídeo com IA que ela já usa.
"""
from pathlib import Path

from comum import DADOS, RAIZ, ler_json

PORTAS = ("CLAUDE.md", "AGENTS.md", "GEMINI.md")  # Claude Code, Codex e Gemini CLI


def da_pessoa() -> Path:
    """A pasta em que a pessoa abre a IA, guardada pelo comecar.py. Sem isso, a de cima do clone."""
    guardada = ler_json(DADOS / "pasta.json", {}).get("pasta")
    if guardada and Path(guardada).is_dir():
        return Path(guardada)
    return RAIZ.parent


def editor() -> Path | None:
    """A pasta de um editor de vídeo com guia de roteiro próprio, se houver um por perto."""
    p = da_pessoa()
    lugares = [p, RAIZ.parent]
    for base in (p, RAIZ.parent):
        try:
            lugares += [d for d in sorted(base.iterdir()) if d.is_dir() and not d.name.startswith(".")]
        except OSError:
            pass
    for d in lugares:
        if (d / ".ferramenta" / "skill" / "referencias" / "roteiro.md").exists():
            return d
    return None


def roteiro() -> dict:
    """Um guia de roteiro só: o do editor, quando ele existe, porque já conhece as correções da pessoa; senão, o daqui."""
    e = editor()
    if e:
        return {"dono": "editor", "guia": e / ".ferramenta/skill/referencias/roteiro.md", "aprovados": e / "roteiros",
                "correcoes": e / "meu-estilo/roteiro.md"}
    return {"dono": "viral", "guia": RAIZ / "skill/referencias/roteiro.md", "aprovados": da_pessoa() / "roteiros",
            "correcoes": DADOS / "meu-roteiro.md"}
