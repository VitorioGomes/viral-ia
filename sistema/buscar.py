"""Busca o que está viralizando no nicho da ficha.

  python sistema/buscar.py semanal     Reels dos criadores de referência (14 dias) e TikTok das palavras (30 dias)
  python sistema/buscar.py radar       Só o TikTok das palavras, dos últimos 7 dias: o que está subindo agora
  python sistema/buscar.py descobrir   Quem mais se destaca nas palavras da ficha, para sugerir criadores de referência

Opções: --so criador1,criador2 (só estes criadores no semanal)

Grava dados/buscas/AAAA-MM-DD-MODO/ranking.md (para a IA ler) e videos.json, e as capas em dados/capas/.
A tela mostra a última busca na aba Em alta.
"""
import argparse, statistics, sys, urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta

from comum import ASSUNTOS, BUSCAS, CAPAS, DADOS, estado_servicos, ficha, gravar_json, ler_json
from fontes import ErroServico, Rodizio

DIAS_SEMANAL = 14     # destaques do Instagram postados nesses dias
BASE_MEDIANA = 30     # dias usados para a média de cada criador
VEZES_MINIMO = 1.5    # Reel entra no ranking a partir de 1,5 vez a mediana do criador
MAX_CAPAS = 150


def mil(n) -> str:
    n = n or 0
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mi".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.0f} mil"
    return str(n)


def links_no_banco() -> set:
    return {(a.get("origem") or {}).get("link") for a in ler_json(ASSUNTOS, [])}


def baixar_capa(v: dict) -> str | None:
    if not v.get("capa_url"):
        return None
    CAPAS.mkdir(parents=True, exist_ok=True)
    arq = CAPAS / f"{v['rede']}-{v['id']}.jpg"
    if not arq.exists():
        try:
            req = urllib.request.Request(v["capa_url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                corpo = r.read()
        except Exception:
            return None
        if not imagem_do_navegador(corpo):
            return None
        arq.write_bytes(corpo)
    return arq.name


def imagem_do_navegador(b: bytes) -> bool:
    """JPEG, PNG ou WebP. O HEIC que o TikTok às vezes manda o navegador não mostra."""
    return b[:3] == b"\xff\xd8\xff" or b[:8] == b"\x89PNG\r\n\x1a\n" or (b[:4] == b"RIFF" and b[8:12] == b"WEBP")


def instagram(rod: Rodizio, criadores: list[str]) -> tuple[list[dict], list[tuple]]:
    destaques, resumo = [], []
    desde = (date.today() - timedelta(days=DIAS_SEMANAL)).isoformat()
    corte = (date.today() - timedelta(days=BASE_MEDIANA)).isoformat()
    for c in criadores:
        try:
            reels = rod.chamar("reels_do_criador", c, BASE_MEDIANA)
        except ErroServico as e:
            resumo.append((c, 0, 0, str(e)))
            print(f"  @{c}: {e}", flush=True)
            continue
        base = [r["views"] for r in reels if r["data"] >= corte and r["views"]] or [r["views"] for r in reels if r["views"]]
        mediana = statistics.median(base) if base else 0
        for r in reels:
            r["mediana"] = mediana
            r["vezes"] = round(r["views"] / mediana, 1) if mediana else 0
            if r["data"] >= desde and r["vezes"] >= VEZES_MINIMO:
                destaques.append(r)
        resumo.append((c, len(reels), mediana, ""))
        print(f"  @{c}: {len(reels)} Reels, mediana de {mil(mediana)} visualizações", flush=True)
    return destaques, resumo


def tiktok(rod: Rodizio, f: dict, dias: int) -> list[dict]:
    vistos = {}
    palavras = [(p, "BR") for p in f["palavras"].get("pt", [])] + [(p, "US") for p in f["palavras"].get("en", [])]
    for palavra, regiao in palavras:
        try:
            lista = rod.chamar("tiktok_palavra", palavra, regiao, dias)
        except ErroServico as e:
            print(f"  TikTok \"{palavra}\": {e}", flush=True)
            continue
        for v in lista:
            if v["id"] in vistos:
                continue
            v["palavra"] = palavra
            v["busca"] = "Brasil" if regiao == "BR" else "Fora"
            v["vezes"] = round(v["views"] / max(v["seguidores"] or 0, 1000), 1)
            vistos[v["id"]] = v
        print(f"  TikTok \"{palavra}\": {len(lista)} vídeos", flush=True)
    minimo = f.get("minimo_views", 10000)
    return [v for v in vistos.values() if v["views"] >= minimo and v["vezes"] >= 1]


def descobrir(rod: Rodizio, f: dict) -> None:
    """Agrupa por criador o que as palavras da ficha trazem, para a IA sugerir criadores de referência."""
    videos = tiktok(rod, f, 30)
    for palavra in f["palavras"].get("pt", []) + f["palavras"].get("en", []):
        try:
            achados = rod.chamar("reels_palavra", palavra, 30)
            for v in achados:
                v["palavra"] = palavra
                videos.append(v)
            print(f"  Instagram \"{palavra}\": {len(achados)} Reels", flush=True)
        except (ErroServico, SystemExit) as e:
            print(f"  Instagram \"{palavra}\": {e}", flush=True)
            break
    por = defaultdict(list)
    for v in videos:
        if v.get("criador"):
            por[(v["rede"], v["criador"])].append(v)
    linhas = []
    for rede, nome in (("instagram", "Instagram"), ("tiktok", "TikTok")):
        grupo = [(c, vs) for (r, c), vs in por.items() if r == rede]
        if not grupo:
            continue
        grupo.sort(key=lambda kv: -max(x["views"] for x in kv[1]))
        seg_col = rede == "tiktok"
        linhas += [f"## {nome}", "", "| Criador |" + (" Seguidores |" if seg_col else "") + " Vídeos que apareceram | Melhor vídeo (views) | Texto do melhor vídeo | Link |",
                   "|---|" + ("---|" if seg_col else "") + "---|---|---|---|"]
        for c, vs in grupo[:20]:
            melhor = max(vs, key=lambda x: x["views"])
            texto = (melhor.get("texto") or "").replace("|", "/").replace("\n", " ")[:100]
            seg = f" {mil(melhor.get('seguidores'))} |" if seg_col else ""
            linhas.append(f"| @{c} |{seg} {len(vs)} | {mil(melhor['views'])} | {texto} | {melhor['link']} |")
        linhas.append("")
    pasta = BUSCAS / f"{date.today().isoformat()}-descobrir"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "criadores.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    print(f"\nGravado em {pasta / 'criadores.md'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["semanal", "radar", "descobrir"])
    ap.add_argument("--so", default="")
    a = ap.parse_args()
    f = ficha()
    rod = Rodizio()

    if a.modo == "descobrir":
        descobrir(rod, f)
        return

    destaques_ig, resumo = [], []
    if a.modo == "semanal":
        criadores = [c.strip().lstrip("@") for c in a.so.split(",") if c.strip()] or [c.lstrip("@") for c in f.get("criadores", [])]
        if criadores:
            print("Instagram, criadores de referência:", flush=True)
            destaques_ig, resumo = instagram(rod, criadores)
    print("TikTok, palavras da ficha:", flush=True)  # cada palavra leva de 10 a 40 segundos
    destaques_tt = tiktok(rod, f, 30 if a.modo == "semanal" else 7)

    no_banco = links_no_banco()
    todos = sorted(destaques_ig, key=lambda v: -v["vezes"]) + sorted(destaques_tt, key=lambda v: -v["vezes"])
    # As duas medidas têm escalas diferentes: cada rede é ordenada à parte, o Instagram primeiro.
    por_vezes = todos
    for v in por_vezes[:MAX_CAPAS]:
        v["capa"] = baixar_capa(v)
    for v in todos:
        v["no_banco"] = v["link"] in no_banco

    pasta = BUSCAS / f"{date.today().isoformat()}-{a.modo}"
    pasta.mkdir(parents=True, exist_ok=True)
    gravar_json(pasta / "videos.json", todos)
    gravar_json(DADOS / "ultima-busca.json", {
        "modo": a.modo,
        "quando": datetime.now().isoformat(timespec="minutes"),
        "pasta": pasta.name,
        "servicos": sorted(rod.usados),
        "videos": [{k: v.get(k) for k in ("rede", "id", "criador", "seguidores", "link", "data", "views", "comentarios",
                                          "envios", "duracao", "texto", "vezes", "mediana", "capa", "busca", "palavra", "no_banco")} for v in por_vezes],
    })

    L = [f"Busca {a.modo} de {date.today().isoformat()}, perfil {f.get('perfil', '')}. Serviços usados: {', '.join(sorted(rod.usados)) or 'nenhum'}.", ""]
    if a.modo == "semanal":
        L += [f"## Instagram: Reels dos últimos {DIAS_SEMANAL} dias com {VEZES_MINIMO} vez a média do criador ou mais", "",
              "Vezes = visualizações ÷ mediana do criador nos últimos 30 dias.", "",
              "| Vezes | Views | Criador | Mediana dele | Data | Coment. | Duração | Já no banco | Texto | Link |", "|---|---|---|---|---|---|---|---|---|---|"]
        for v in sorted(destaques_ig, key=lambda v: -v["vezes"]):
            texto = v["texto"].replace("|", "/").replace("\n", " ")[:90]
            L.append(f"| {v['vezes']} | {mil(v['views'])} | @{v['criador']} | {mil(v['mediana'])} | {v['data']} | {v['comentarios']} | {v['duracao']} s | {'sim' if v['no_banco'] else ''} | {texto} | {v['link']} |")
        L += ["", "| Criador | Reels lidos | Mediana | Erro |", "|---|---|---|---|"]
        L += [f"| @{c} | {n} | {mil(m)} | {e} |" for c, n, m, e in resumo]
        L.append("")
    L += [f"## TikTok: vídeos que foram além do tamanho do perfil ({'30' if a.modo == 'semanal' else '7'} dias)", "",
          "Vezes = visualizações ÷ seguidores do criador (mínimo de 1.000). Brasil = palavra em português; Fora = em inglês.", "",
          "| Vezes | Views | Busca | Criador | Seguidores | Data | Envios | Duração | Já no banco | Texto | Link |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in sorted(destaques_tt, key=lambda v: -v["vezes"]):
        texto = v["texto"].replace("|", "/").replace("\n", " ")[:90]
        L.append(f"| {v['vezes']} | {mil(v['views'])} | {v['busca']} | @{v['criador']} | {mil(v['seguidores'])} | {v['data']} | {mil(v['envios'])} | {v['duracao']} s | {'sim' if v['no_banco'] else ''} | {texto} | {v['link']} |")
    est = estado_servicos()
    L += ["", "## Créditos", ""]
    for nome, e in est.items():
        if e.get("creditos") is not None:
            L.append(f"- {nome}: {e['creditos']} créditos")
        if e.get("bloqueado_ate"):
            L.append(f"- {nome}: sem crédito até {e['bloqueado_ate']}")
    (pasta / "ranking.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\n{len(destaques_ig)} destaques no Instagram e {len(destaques_tt)} no TikTok. Ranking em {pasta / 'ranking.md'}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
