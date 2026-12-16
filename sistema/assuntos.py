"""O banco de assuntos: cada proposta tirada de um vídeo que deu certo.

  python sistema/assuntos.py novo ARQUIVO.json      grava as propostas do arquivo (uma lista)
  python sistema/assuntos.py listar [STATUS]        mostra o banco (Proposto, Escolhido, Usado, Descartado)
  python sistema/assuntos.py status ID STATUS [MOTIVO]

Cada proposta no arquivo:
  {"video": "ID do vídeo na busca", "titulo": "...", "por_que": "...", "o_que_modelar": "...",
   "angulo": "...", "gancho": "...", "urgente": false}
O vídeo de origem (link, criador, números, capa) é puxado da busca pelo ID.
Proposta cujo vídeo já está no banco é pulada: o banco também serve para não repetir assunto.
"""
import sys
from datetime import date

from comum import ASSUNTOS, gravar_json, ler_json
from transcrever import videos_das_buscas

STATUS = ["Proposto", "Escolhido", "Usado", "Descartado"]
CAMPOS_ORIGEM = ("rede", "id", "criador", "seguidores", "link", "data", "views", "vezes", "mediana", "capa", "busca", "fonte")


def banco() -> list[dict]:
    return ler_json(ASSUNTOS, [])


def novos(propostas: list[dict]) -> tuple[int, list[str]]:
    b = banco()
    links = {(a.get("origem") or {}).get("link") for a in b}
    videos = videos_das_buscas()
    proximo = max((a["id"] for a in b), default=0) + 1
    gravados, avisos = 0, []
    for p in propostas:
        v = videos.get(str(p.get("video", "")))
        if not v:
            avisos.append(f"\"{p.get('titulo')}\": o vídeo {p.get('video')} não está em nenhuma busca")
            continue
        if v["link"] in links:
            avisos.append(f"\"{p.get('titulo')}\": esse vídeo já está no banco")
            continue
        b.append({
            "id": proximo,
            "titulo": p["titulo"].strip(),
            "status": "Proposto",
            "urgente": bool(p.get("urgente")),
            "criado": date.today().isoformat(),
            "origem": {k: v.get(k) for k in CAMPOS_ORIGEM},
            "por_que": p.get("por_que", "").strip(),
            "o_que_modelar": p.get("o_que_modelar", "").strip(),
            "angulo": p.get("angulo", "").strip(),
            "gancho": p.get("gancho", "").strip(),
        })
        links.add(v["link"])
        proximo += 1
        gravados += 1
    gravar_json(ASSUNTOS, b)
    return gravados, avisos


def mudar_status(id_: int, status: str, motivo: str = "") -> dict:
    status = status.capitalize()
    if status not in STATUS:
        raise ValueError(f"Status deve ser um destes: {', '.join(STATUS)}")
    b = banco()
    for a in b:
        if a["id"] == id_:
            a["status"] = status
            if status == "Descartado" and motivo:
                a["motivo"] = motivo
            gravar_json(ASSUNTOS, b)
            return a
    raise ValueError(f"Não existe o assunto {id_}")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "novo":
        import json
        from pathlib import Path
        dados = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        n, avisos = novos(dados if isinstance(dados, list) else [dados])
        print(f"{n} proposta(s) gravada(s).")
        for a in avisos:
            print(f"  pulada: {a}")
    elif cmd == "listar":
        filtro = sys.argv[2].capitalize() if len(sys.argv) > 2 else None
        for a in banco():
            if filtro and a["status"] != filtro:
                continue
            o = a["origem"]
            print(f"{a['id']:>4}  {a['status']:<10} {'URGENTE ' if a.get('urgente') else ''}{a['titulo']}  "
                  f"(@{o.get('criador')}, {o.get('views'):,} views, {o.get('link')})")
    elif cmd == "status":
        a = mudar_status(int(sys.argv[2]), sys.argv[3], " ".join(sys.argv[4:]))
        print(f"{a['id']}: {a['titulo']} -> {a['status']}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
