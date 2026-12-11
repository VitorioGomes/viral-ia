"""Os dois serviços que leem o Instagram e o TikTok: ScrapeCreators e Apify.

Cada um devolve os vídeos no mesmo formato, para o resto do sistema não saber de onde vieram:
  rede, id, criador, seguidores, link, data, views, curtidas, comentarios, envios, salvos,
  duracao, texto, video_url, capa_url

Quando o crédito de um acaba, ele levanta SemCredito, e a busca passa para o outro.
As respostas ficam guardadas por 12 horas em dados/cache: repetir a busca no mesmo dia não gasta.
"""
import hashlib, json, time, urllib.error, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone

from comum import DADOS, anotar_servico

CACHE = DADOS / "cache"
CACHE_HORAS = 12


class SemCredito(Exception):
    def __init__(self, servico: str, detalhe: str = ""):
        super().__init__(f"{servico}: sem crédito. {detalhe}".strip())
        self.servico = servico


class ErroServico(Exception):
    pass


def _guardado(chave: dict):
    nome = CACHE / (hashlib.md5(json.dumps(chave, sort_keys=True).encode()).hexdigest()[:20] + ".json")
    if nome.exists() and time.time() - nome.stat().st_mtime < CACHE_HORAS * 3600:
        return nome, json.loads(nome.read_text(encoding="utf-8"))
    return nome, None


def _guardar(nome, dados):
    CACHE.mkdir(parents=True, exist_ok=True)
    nome.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")


def _data(ts) -> str:
    if isinstance(ts, (int, float)) and ts:
        return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()
    if isinstance(ts, str) and ts:
        return ts[:10]
    return ""


def _primeiro(lista):
    return lista[0] if lista else None


def _imagem(*listas) -> str | None:
    """A primeira imagem que o navegador abre: o TikTok às vezes manda HEIC, que ele não mostra."""
    urls = [u for l in listas for u in l if u]
    return next((u for u in urls if ".heic" not in u.lower()), None)


# ---------------------------------------------------------------- ScrapeCreators

class ScrapeCreators:
    nome = "scrapecreators"
    BASE = "https://api.scrapecreators.com"

    def __init__(self, chave: str):
        self.chave = chave

    def _pedir(self, caminho: str, q: dict) -> dict:
        nome, d = _guardado({"s": self.nome, "c": caminho, "q": q})
        if d is not None:
            return d
        req = urllib.request.Request(f"{self.BASE}{caminho}?{urllib.parse.urlencode(q)}", headers={"x-api-key": self.chave})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            corpo = e.read().decode("utf-8", "replace")[:300]
            if e.code == 402:
                anotar_servico(self.nome, creditos=0)
                raise SemCredito(self.nome, "Os créditos acabaram.")
            if e.code in (401, 403):
                raise ErroServico(f"ScrapeCreators recusou a chave (HTTP {e.code}). Confira a chave no .env.")
            raise ErroServico(f"ScrapeCreators HTTP {e.code}: {corpo}")
        except urllib.error.URLError as e:
            raise ErroServico(f"Sem conexão com o ScrapeCreators: {e.reason}")
        if d.get("credits_remaining") is not None:
            anotar_servico(self.nome, creditos=d["credits_remaining"])
        _guardar(nome, d)
        return d

    def reels_do_criador(self, criador: str, dias: int, paginas: int = 3) -> list[dict]:
        limite = (date.today() - timedelta(days=dias)).isoformat()
        saida, max_id = [], None
        for _ in range(paginas):
            q = {"handle": criador}
            if max_id:
                q["max_id"] = max_id
            d = self._pedir("/v1/instagram/user/reels", q)
            for it in d.get("items", []):
                m = it.get("media", it)
                saida.append({
                    "rede": "instagram",
                    "id": m.get("code"),
                    "criador": criador,
                    "seguidores": None,
                    "link": f"https://www.instagram.com/reel/{m.get('code')}/",
                    "data": _data(m.get("taken_at")),
                    "views": m.get("play_count") or m.get("view_count") or 0,
                    "curtidas": m.get("like_count") or 0,
                    "comentarios": m.get("comment_count") or 0,
                    "envios": m.get("reshare_count") or 0,
                    "salvos": 0,
                    "duracao": round(m.get("video_duration") or 0),
                    "texto": ((m.get("caption") or {}).get("text") or "")[:300],
                    "video_url": (_primeiro(m.get("video_versions") or []) or {}).get("url"),
                    "capa_url": (_primeiro((m.get("image_versions2") or {}).get("candidates") or []) or {}).get("url"),
                })
            info = d.get("paging_info") or {}
            max_id = info.get("max_id")
            mais_velho = min((v["data"] for v in saida if v["data"]), default=None)
            if not info.get("more_available") or not max_id or (mais_velho and mais_velho < limite):
                break
        return [v for v in saida if v["id"]]

    def tiktok_palavra(self, palavra: str, regiao: str, dias: int) -> list[dict]:
        periodo = "yesterday" if dias <= 1 else "this-week" if dias <= 7 else "this-month"
        d = self._pedir("/v1/tiktok/search/keyword", {"query": palavra, "date_posted": periodo, "sort_by": "relevance", "region": regiao})
        saida = []
        for it in d.get("search_item_list") or d.get("aweme_list") or []:
            v = it.get("aweme_info", it)
            autor, st, video = v.get("author") or {}, v.get("statistics") or {}, v.get("video") or {}
            if not v.get("aweme_id") or v.get("is_ads") or v.get("is_ad"):
                continue  # anúncio pago não é vídeo que viralizou
            saida.append({
                "rede": "tiktok",
                "id": v["aweme_id"],
                "criador": autor.get("unique_id"),
                "seguidores": autor.get("follower_count") or 0,
                "link": f"https://www.tiktok.com/@{autor.get('unique_id')}/video/{v['aweme_id']}",
                "data": _data(v.get("create_time")),
                "views": st.get("play_count") or 0,
                "curtidas": st.get("digg_count") or 0,
                "comentarios": st.get("comment_count") or 0,
                "envios": st.get("share_count") or 0,
                "salvos": st.get("collect_count") or 0,
                "duracao": round((video.get("duration") or 0) / 1000),
                "texto": (v.get("desc") or "")[:300],
                "video_url": _primeiro((video.get("play_addr") or {}).get("url_list") or []),
                "capa_url": _imagem((video.get("cover") or {}).get("url_list") or [], (video.get("origin_cover") or {}).get("url_list") or []),
            })
        return saida

    def reels_palavra(self, palavra: str, dias: int) -> list[dict]:
        """Reels do Instagram por palavra. Serve para descobrir criadores quando a ficha é montada."""
        periodo = "last-week" if dias <= 7 else "last-month" if dias <= 31 else "last-year"
        d = self._pedir("/v2/instagram/reels/search", {"query": palavra, "date_posted": periodo, "page": 1})
        saida = []
        for r in d.get("reels") or []:
            if not r.get("shortcode"):
                continue
            saida.append({
                "rede": "instagram",
                "id": r["shortcode"],
                "criador": (r.get("owner") or {}).get("username"),
                "seguidores": (r.get("owner") or {}).get("follower_count"),
                "link": f"https://www.instagram.com/reel/{r['shortcode']}/",
                "data": _data(r.get("taken_at")),
                "views": r.get("video_view_count") or r.get("video_play_count") or 0,
                "curtidas": r.get("like_count") or 0,
                "comentarios": r.get("comment_count") or 0,
                "envios": 0,
                "salvos": 0,
                "duracao": round(r.get("video_duration") or 0),
                "texto": (r.get("caption") or "")[:300],
                "video_url": r.get("video_url"),
                "capa_url": r.get("thumbnail_src") or r.get("display_url"),
            })
        return saida


# ---------------------------------------------------------------- Apify

class Apify:
    nome = "apify"
    BASE = "https://api.apify.com/v2/acts"

    def __init__(self, chave: str):
        self.chave = chave

    def _rodar(self, ator: str, entrada: dict) -> list:
        nome, d = _guardado({"s": self.nome, "a": ator, "e": entrada})
        if d is not None:
            return d
        url = f"{self.BASE}/{ator}/run-sync-get-dataset-items?{urllib.parse.urlencode({'token': self.chave, 'timeout': 280})}"
        req = urllib.request.Request(url, data=json.dumps(entrada).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            corpo = e.read().decode("utf-8", "replace")[:400]
            baixo = corpo.lower()
            if e.code == 402 or any(p in baixo for p in ("usage", "limit", "credit", "insufficient", "payment")):
                # No plano grátis, o Apify bloqueia até o próximo mês.
                hoje = date.today()
                proximo = (hoje.replace(day=1) + timedelta(days=32)).replace(day=1)
                anotar_servico(self.nome, bloqueado_ate=proximo.isoformat())
                raise SemCredito(self.nome, f"O crédito grátis do mês acabou; volta em {proximo.isoformat()}.")
            if e.code == 401:
                raise ErroServico("O Apify recusou o token (HTTP 401). Confira o token no .env.")
            raise ErroServico(f"Apify HTTP {e.code}: {corpo}")
        except urllib.error.URLError as e:
            raise ErroServico(f"Sem conexão com o Apify: {e.reason}")
        if isinstance(d, dict) and d.get("error"):
            raise ErroServico(f"Apify: {d['error']}")
        anotar_servico(self.nome, bloqueado_ate=None)
        _guardar(nome, d)
        return d

    def reels_do_criador(self, criador: str, dias: int, paginas: int = 3) -> list[dict]:
        itens = self._rodar("apify~instagram-reel-scraper", {
            "username": [criador],
            "resultsLimit": 12 * paginas,
            "onlyPostsNewerThan": f"{dias} days",
            "skipPinnedPosts": True,
        })
        saida = []
        for m in itens:
            codigo = m.get("shortCode")
            if not codigo:
                continue
            saida.append({
                "rede": "instagram",
                "id": codigo,
                "criador": m.get("ownerUsername") or criador,
                "seguidores": None,
                "link": f"https://www.instagram.com/reel/{codigo}/",
                "data": _data(m.get("timestamp")),
                "views": m.get("videoPlayCount") or m.get("videoViewCount") or 0,
                "curtidas": m.get("likesCount") or 0,
                "comentarios": m.get("commentsCount") or 0,
                "envios": m.get("sharesCount") or 0,
                "salvos": 0,
                "duracao": round(m.get("videoDuration") or 0),
                "texto": (m.get("caption") or "")[:300],
                "video_url": m.get("videoUrl"),
                "capa_url": m.get("displayUrl"),
            })
        return saida

    def tiktok_palavra(self, palavra: str, regiao: str, dias: int) -> list[dict]:
        itens = self._rodar("clockworks~tiktok-scraper", {
            "searchQueries": [palavra],
            "resultsPerPage": 30,
            "shouldDownloadVideos": False,
            "shouldDownloadCovers": False,
            "shouldDownloadSubtitles": False,
            "shouldDownloadSlideshowImages": False,
        })
        # O filtro de data do Apify é cobrado à parte: a data é filtrada aqui.
        desde = (date.today() - timedelta(days=dias)).isoformat()
        saida = []
        for v in itens:
            autor, meta = v.get("authorMeta") or {}, v.get("videoMeta") or {}
            data = _data(v.get("createTimeISO") or v.get("createTime"))
            if not v.get("id") or v.get("isAd") or (data and data < desde):
                continue
            saida.append({
                "rede": "tiktok",
                "id": str(v["id"]),
                "criador": autor.get("name"),
                "seguidores": autor.get("fans") or 0,
                "link": v.get("webVideoUrl") or f"https://www.tiktok.com/@{autor.get('name')}/video/{v['id']}",
                "data": data,
                "views": v.get("playCount") or 0,
                "curtidas": v.get("diggCount") or 0,
                "comentarios": v.get("commentCount") or 0,
                "envios": v.get("shareCount") or 0,
                "salvos": v.get("collectCount") or 0,
                "duracao": round(meta.get("duration") or 0),
                "texto": (v.get("text") or "")[:300],
                "video_url": None,
                "capa_url": meta.get("coverUrl") or meta.get("originalCoverUrl"),
            })
        return saida

    def reels_palavra(self, palavra: str, dias: int) -> list[dict]:
        raise ErroServico("A busca de Reels por palavra só existe no ScrapeCreators.")


def servicos_ativos() -> list:
    """Os serviços com chave, na ordem de uso, sem o Apify enquanto ele estiver bloqueado no mês."""
    from comum import chaves, estado_servicos
    k, est = chaves(), estado_servicos()
    hoje = date.today().isoformat()
    lista = []
    if "scrapecreators" in k:
        lista.append(ScrapeCreators(k["scrapecreators"]))
    if "apify" in k and not ((est.get("apify") or {}).get("bloqueado_ate") or "") > hoje:
        lista.append(Apify(k["apify"]))
    return lista


class Rodizio:
    """Usa o primeiro serviço que tem crédito; quando ele acaba, passa para o próximo e não volta nesta busca."""

    def __init__(self):
        self.lista = servicos_ativos()
        if not self.lista:
            raise SystemExit("Nenhum serviço com crédito. Coloque a chave do ScrapeCreators ou do Apify no .env (ver skill/referencias/servicos.md).")
        self.usados = set()

    def chamar(self, metodo: str, *args, **kw) -> list[dict]:
        while self.lista:
            s = self.lista[0]
            try:
                r = getattr(s, metodo)(*args, **kw)
                self.usados.add(s.nome)
                return r
            except SemCredito as e:
                print(f"  {e} Passando para o próximo serviço.", flush=True)
                self.lista.pop(0)
        raise SystemExit("Os créditos dos serviços acabaram. Veja skill/referencias/servicos.md.")
