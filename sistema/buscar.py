"""Busca o que está dando certo no nicho da ficha. O Instagram por assunto vem primeiro.

  python sistema/buscar.py             escolhe sozinho: completa se a última tem 7 dias ou mais; senão, rápida
  python sistema/buscar.py completa    Instagram por assunto, criadores de referência e TikTok
  python sistema/buscar.py rapida      só o Instagram por assunto, dos últimos 7 dias
  python sistema/buscar.py descobrir   quem mais se destaca nas palavras da ficha, para sugerir criadores
  python sistema/buscar.py palavras "receita fit, marmita"   confere se as palavras servem, antes de ir para a ficha

Grava dados/buscas/AAAA-MM-DD-MODO/ranking.md (para a IA ler) e videos.json, e as capas em dados/capas/.
A tela mostra a última busca na aba Em alta.
"""
import argparse, io, re, statistics, sys, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

from comum import ASSUNTOS, BUSCAS, CAPAS, DADOS, dias_desde, estado_servicos, ficha, gravar_json, ler_json, ultima
from fontes import ErroServico, Rodizio, SemPagina

RECENTE = {"completa": 30, "rapida": 7}   # até quantos dias um vídeo é "do momento"
PAGINAS = {"completa": 4, "rapida": 2}    # páginas de populares por palavra
CORRIGIR = {"completa": 12, "rapida": 6}   # vídeos recentes que têm as visualizações conferidas uma a uma
SEMPRE = 15           # assuntos mais antigos, que funcionam o ano todo
BASE_MEDIANA = 30     # dias usados para a média de cada criador
VEZES_MINIMO = 1.5    # o Reel do criador de referência entra a partir de 1,5 vez a mediana dele
PALAVRAS_TIKTOK = 2   # de cada língua: o TikTok é complemento
JUNTOS = 4            # leituras ao mesmo tempo
POUCOS = 5            # palavra em português com menos recentes que isso lê mais páginas
PUBLI = re.compile(r"#\s?(publi\w*|ad|ads|anuncio|anúncio|sponsored|parceriapaga|paidpartnership)\b|parceria paga|paid partnership|\bpublicidade\b", re.I)


def mil(n) -> str:
    n = n or 0
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mi".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.0f} mil"
    return str(round(n))


def links_no_banco() -> set:
    return {(a.get("origem") or {}).get("link") for a in ler_json(ASSUNTOS, [])}


def _baixar(url: str) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except Exception:
        return None


def converter_heic(corpo: bytes) -> bytes | None:
    """HEIC para JPG, com o PyAV, que já vem com o programa da transcrição."""
    try:
        import av
        with av.open(io.BytesIO(corpo)) as c:
            for quadro in c.decode(video=0):
                saida = io.BytesIO()
                quadro.to_image().save(saida, "JPEG", quality=85)
                return saida.getvalue()
    except Exception:
        return None


def baixar_capa(v: dict) -> str | None:
    if not v.get("capa_url"):
        return None
    CAPAS.mkdir(parents=True, exist_ok=True)
    arq = CAPAS / f"{v['rede']}-{v['id']}.jpg"
    if not arq.exists():
        corpo = _baixar(v["capa_url"])
        if corpo and not imagem_do_navegador(corpo):
            corpo = converter_heic(corpo)  # o TikTok costuma mandar a capa em HEIC
        if not corpo:
            return None
        arq.write_bytes(corpo)
    return arq.name


def imagem_do_navegador(b: bytes) -> bool:
    """JPEG, PNG ou WebP. O HEIC que o TikTok às vezes manda o navegador não mostra."""
    return b[:3] == b"\xff\xd8\xff" or b[:8] == b"\x89PNG\r\n\x1a\n" or (b[:4] == b"RIFF" and b[8:12] == b"WEBP")


def publi(v: dict) -> bool:
    """Anúncio marcado pelo criador: a visualização foi comprada."""
    return bool(PUBLI.search(v.get("texto") or ""))


def palavras(f: dict) -> list[tuple[str, str]]:
    p = f["palavras"]
    return [(x, "BR") for x in p.get("pt", [])] + [(x, "US") for x in p.get("en", [])]


def por_assunto(rod: Rodizio, f: dict, modo: str) -> tuple[list[dict], list[dict]]:
    """Os Reels de um assunto, seja quem for o criador: os do momento e os que funcionam o ano todo."""
    vistos: dict[str, dict] = {}
    corte = (date.today() - timedelta(days=RECENTE[modo])).isoformat()

    def ler(par):
        palavra, regiao = par
        lista, paginas, obs = [], 1, ""
        try:
            lista += rod.chamar("populares", palavra, PAGINAS[modo])
            if regiao == "BR" and sum(v["data"] >= corte for v in lista) < POUCOS:
                paginas = PAGINAS[modo] - 1
        except SemPagina:
            paginas, obs = PAGINAS[modo] - 1, " (sem página de populares: só os recentes)"
        except ErroServico as e:
            obs = f" ({e})"
        try:
            lista += rod.chamar("recentes", palavra, regiao, RECENTE[modo], paginas)
        except ErroServico as e:
            obs += f" ({e})"
        print(f"  \"{palavra}\": {len(lista)} Reels{obs}", flush=True)
        return palavra, regiao, lista

    with ThreadPoolExecutor(JUNTOS) as fila:
        lidos = list(fila.map(ler, palavras(f)))
    for palavra, regiao, lista in lidos:
        for v in lista:
            antes = vistos.get(v["id"])
            if antes:
                if palavra not in antes["palavras"]:
                    antes["palavras"].append(palavra)
                if antes.get("aproximado") and not v.get("aproximado"):
                    antes["views"] = v["views"]
                    antes.pop("aproximado")
                continue
            vistos[v["id"]] = {**v, "palavras": [palavra], "busca": "Brasil" if regiao == "BR" else "Fora", "fonte": "assunto"}

    anuncios = [i for i, v in vistos.items() if publi(v)]
    for i in anuncios:
        vistos.pop(i)
    if anuncios:
        print(f"  {len(anuncios)} anúncio(s) marcado(s) ficaram de fora", flush=True)
    ano = (date.today() - timedelta(days=365)).isoformat()
    ordem = lambda v: -v["views"]
    momento = sorted((v for v in vistos.values() if v["data"] >= corte), key=ordem)

    def corrigir(v):
        try:
            rod.chamar("numero_real", v)
        except ErroServico:
            pass

    with ThreadPoolExecutor(JUNTOS) as fila:
        list(fila.map(corrigir, [v for v in momento if v.get("aproximado")][:CORRIGIR[modo]]))
    minimo = f.get("minimo_views", 10000)
    momento = sorted((v for v in momento if v["views"] >= minimo), key=ordem)
    sempre = sorted((v for v in vistos.values() if ano <= v["data"] < corte and v["views"] >= minimo), key=ordem)[:SEMPRE]
    for v in sempre:
        v["fonte"] = "sempre"
    return momento, sempre if modo == "completa" else []


def criadores_da_ficha(rod: Rodizio, criadores: list[str], minimo: int) -> tuple[list[dict], list[tuple]]:
    destaques, resumo = [], []
    corte = (date.today() - timedelta(days=BASE_MEDIANA)).isoformat()

    def ler(c):
        try:
            return c, rod.chamar("reels_do_criador", c, BASE_MEDIANA), ""
        except ErroServico as e:
            return c, [], str(e)

    with ThreadPoolExecutor(JUNTOS) as fila:
        lidos = list(fila.map(ler, criadores))
    for c, reels, erro in lidos:
        if erro:
            resumo.append((c, 0, 0, erro))
            print(f"  @{c}: {erro}", flush=True)
            continue
        base = [r["views"] for r in reels if r["data"] >= corte and r["views"]] or [r["views"] for r in reels if r["views"]]
        mediana = statistics.median(base) if base else 0
        for r in reels:
            r["mediana"] = mediana
            r["vezes"] = round(r["views"] / mediana, 1) if mediana else 0
            if r["data"] >= corte and r["vezes"] >= VEZES_MINIMO and r["views"] >= minimo and not publi(r):
                destaques.append({**r, "fonte": "criador"})
        resumo.append((c, len(reels), mediana, ""))
        print(f"  @{c}: {len(reels)} Reels, mediana de {mil(mediana)} visualizações", flush=True)
    return sorted(destaques, key=lambda v: -v["vezes"]), resumo


def tiktok(rod: Rodizio, f: dict, dias: int) -> list[dict]:
    vistos = {}
    p = palavras(f)
    usar = [x for x in p if x[1] == "BR"][:PALAVRAS_TIKTOK] + [x for x in p if x[1] == "US"][:PALAVRAS_TIKTOK]

    def ler(par):
        try:
            return *par, rod.chamar("tiktok_palavra", *par, dias), ""
        except ErroServico as e:
            return *par, [], str(e)

    with ThreadPoolExecutor(JUNTOS) as fila:
        lidos = list(fila.map(ler, usar))
    for palavra, regiao, lista, erro in lidos:
        if erro:
            print(f"  \"{palavra}\": {erro}", flush=True)
            continue
        for v in lista:
            if v["id"] in vistos:
                continue
            v |= {"palavras": [palavra], "busca": "Brasil" if regiao == "BR" else "Fora", "fonte": "tiktok",
                  "vezes": round(v["views"] / max(v["seguidores"] or 0, 1000), 1)}
            vistos[v["id"]] = v
        print(f"  \"{palavra}\": {len(lista)} vídeos", flush=True)
    minimo = f.get("minimo_views", 10000)
    return sorted((v for v in vistos.values() if v["views"] >= minimo and v["vezes"] >= 1 and not publi(v)), key=lambda v: -v["views"])


def limpo(v: dict, n: int = 140) -> str:
    return (v.get("texto") or "").replace("|", "/").replace("\n", " ")[:n]


def descobrir(rod: Rodizio, f: dict) -> None:
    """Quem aparece entre os populares do nicho, para a IA sugerir criadores de referência."""
    ja = {c.lstrip("@").lower() for c in f.get("criadores", [])}
    corte = (date.today() - timedelta(days=120)).isoformat()
    por = defaultdict(dict)
    for palavra, _ in palavras(f):
        try:
            achados = rod.chamar("populares", palavra, PAGINAS["completa"])
        except ErroServico as e:
            print(f"  \"{palavra}\": {e}", flush=True)
            continue
        print(f"  \"{palavra}\": {len(achados)} Reels", flush=True)
        for v in achados:
            if v["criador"] and v["data"] >= corte:
                por[v["criador"]][v["id"]] = v
    grupo = sorted(por.items(), key=lambda kv: (-len(kv[1]), -max(v["views"] for v in kv[1].values())))[:40]
    linhas = [f"Quem apareceu entre os populares do nicho nos últimos 4 meses ({date.today().isoformat()}).", "",
              "| Criador | Na ficha | Reels que apareceram | Melhor (views) | Texto do melhor | Link |", "|---|---|---|---|---|---|"]
    for c, vs in grupo:
        m = max(vs.values(), key=lambda v: v["views"])
        linhas.append(f"| @{c} | {'sim' if c.lower() in ja else ''} | {len(vs)} | {mil(m['views'])} | {limpo(m, 100)} | {m['link']} |")
    pasta = BUSCAS / f"{date.today().isoformat()}-descobrir"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "criadores.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    print(f"\nGravado em {pasta / 'criadores.md'}")


def conferir_palavras(rod: Rodizio, lista: list[str]) -> None:
    """Uma página de populares de cada palavra: se existe, quantos são recentes e o que o Instagram sugere."""
    corte = (date.today() - timedelta(days=60)).isoformat()
    for palavra in lista:
        try:
            vs = rod.chamar("populares", palavra, 1)
        except SemPagina:
            print(f"- {palavra}: FRACA, sem página de populares")
            continue
        except ErroServico as e:
            print(f"- {palavra}: {e}")
            continue
        sugeridos = [t for s in rod.lista for t in getattr(s, "sugeridos", {}).get(palavra, [])][:6]
        print(f"- {palavra}: boa, {sum(v['data'] >= corte for v in vs)} de {len(vs)} dos últimos 60 dias, o maior com {mil(max((v['views'] for v in vs), default=0))}"
              + (f". O Instagram sugere: {', '.join(sugeridos)}" if sugeridos else ""))


def tabela_assunto(lista: list[dict]) -> list[str]:
    L = ["| Views | Data | Criador | Busca | Palavras | Já no banco | Texto | Link |", "|---|---|---|---|---|---|---|---|"]
    for v in lista:
        L.append(f"| {'mais de ' if v.get('aproximado') else ''}{mil(v['views'])} | {v['data']} | @{v['criador']} | {v['busca']} | "
                 f"{', '.join(v['palavras'])} | {'sim' if v['no_banco'] else ''} | {limpo(v)} | {v['link']} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", nargs="?", default="", choices=["", "completa", "rapida", "descobrir", "palavras"])
    ap.add_argument("lista", nargs="?", default="")
    a = ap.parse_args()
    rod = Rodizio()
    if a.modo == "palavras":
        return conferir_palavras(rod, [p.strip() for p in a.lista.split(",") if p.strip()])
    f = ficha()
    if a.modo == "descobrir":
        return descobrir(rod, f)
    modo = a.modo
    if not modo:
        d = dias_desde(ultima("completa"))
        modo = "completa" if d is None or d >= 7 else "rapida"
    print(f"Busca {'completa' if modo == 'completa' else 'rápida'}.\nInstagram por assunto:", flush=True)
    momento, sempre = por_assunto(rod, f, modo)

    dos_criadores, resumo, tt = [], [], []
    if modo == "completa":
        criadores = [c.lstrip("@") for c in f.get("criadores", [])]
        if criadores:
            print("Criadores de referência:", flush=True)
            dos_criadores, resumo = criadores_da_ficha(rod, criadores, f.get("minimo_views", 10000))
        # No crédito grátis do Apify o TikTok fica de fora: o dinheiro vai para o Instagram.
        if rod.atual == "scrapecreators":
            print("TikTok:", flush=True)
            tt = tiktok(rod, f, 30)

    no_banco = links_no_banco()
    ja_vistos, todos = set(), []
    medidas = {v["id"]: v for v in dos_criadores}
    for v in momento + sempre:
        if v["id"] in medidas:  # o mesmo vídeo veio pelos dois caminhos: guarda também as "vezes"
            v |= {k: medidas[v["id"]][k] for k in ("vezes", "mediana", "views")}
            v.pop("aproximado", None)
    momento.sort(key=lambda v: -v["views"])
    for v in momento + dos_criadores + tt + sempre:
        if v["id"] not in ja_vistos:
            ja_vistos.add(v["id"])
            todos.append(v)
    print("Baixando as capas...", flush=True)
    with ThreadPoolExecutor(JUNTOS) as fila:
        capas = list(fila.map(baixar_capa, todos))
    for v, capa in zip(todos, capas):
        v["capa"] = capa
        v["no_banco"] = v["link"] in no_banco
    for v in dos_criadores:
        v.setdefault("no_banco", v["link"] in no_banco)

    pasta = BUSCAS / f"{date.today().isoformat()}-{modo}"
    pasta.mkdir(parents=True, exist_ok=True)
    gravar_json(pasta / "videos.json", todos)
    gravar_json(DADOS / "ultima-busca.json", {
        "modo": modo,
        "quando": datetime.now().isoformat(timespec="minutes"),
        "pasta": pasta.name,
        "servicos": sorted(rod.usados),
        "videos": [{k: v.get(k) for k in ("rede", "id", "criador", "seguidores", "link", "data", "views", "comentarios", "duracao",
                                          "texto", "vezes", "mediana", "capa", "busca", "palavras", "fonte", "no_banco")} for v in todos],
    })

    L = [f"Busca {modo} de {date.today().isoformat()}, perfil {f.get('perfil', '')}. Serviços usados: {', '.join(sorted(rod.usados)) or 'nenhum'}.", "",
         f"## Instagram: o que estourou nos últimos {RECENTE[modo]} dias", "",
         "Vídeos do assunto, seja quem for o criador. A visualização alta já basta.", "", *tabela_assunto(momento), ""]
    if dos_criadores or resumo:
        L += ["## Instagram: criadores de referência", "", "Vezes = visualizações ÷ mediana do próprio criador nos últimos 30 dias.", "",
              "| Vezes | Views | Criador | Data | Coment. | Duração | Já no banco | Texto | Link |", "|---|---|---|---|---|---|---|---|---|"]
        for v in dos_criadores:
            L.append(f"| {v['vezes']} | {mil(v['views'])} | @{v['criador']} | {v['data']} | {v['comentarios']} | {v['duracao']} s | "
                     f"{'sim' if v['no_banco'] else ''} | {limpo(v)} | {v['link']} |")
        L += ["", "| Criador | Reels lidos | Mediana | Erro |", "|---|---|---|---|"]
        L += [f"| @{c} | {n} | {mil(m)} | {e} |" for c, n, m, e in resumo] + [""]
    if tt:
        L += ["## TikTok (complemento, 30 dias)", "", "Vezes = visualizações ÷ seguidores.", "",
              "| Views | Vezes | Busca | Criador | Data | Duração | Já no banco | Texto | Link |", "|---|---|---|---|---|---|---|---|---|"]
        for v in tt:
            L.append(f"| {mil(v['views'])} | {v['vezes']} | {v['busca']} | @{v['criador']} | {v['data']} | {v['duracao']} s | "
                     f"{'sim' if v['no_banco'] else ''} | {limpo(v)} | {v['link']} |")
        L.append("")
    if sempre:
        L += ["## Instagram: funciona o ano todo", "", "Os mais vistos do último ano, fora os do momento. Não são novidade: são assuntos que o nicho sempre assiste.", "",
              *tabela_assunto(sempre), ""]
    rod.atualizar_saldo()
    L += ["## Créditos", ""]
    for nome, e in estado_servicos().items():
        if e.get("creditos") is not None:
            L.append(f"- {nome}: {e['creditos']} créditos")
        if e.get("saldo_usd"):
            L.append(f"- {nome}: US$ {e['saldo_usd']:.2f} de crédito; renova em {e.get('renova_em')}")
        if e.get("bloqueado_ate"):
            L.append(f"- {nome}: sem crédito até {e['bloqueado_ate']}")
    (pasta / "ranking.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\n{len(momento)} Reels do momento, {len(dos_criadores)} dos criadores, {len(tt)} do TikTok e {len(sempre)} que funcionam o ano todo. "
          f"Ranking em {pasta / 'ranking.md'}")
    d = dias_desde(ultima("descobrir"))
    if modo == "completa" and (d is None or d >= 30):
        print("CRIADORES: já faz mais de um mês que a lista não é revista. Depois de entregar os assuntos, ofereça procurar criadores novos (buscar.py descobrir).")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
