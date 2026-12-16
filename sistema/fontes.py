"""Os dois serviços que leem o Instagram e o TikTok: ScrapeCreators e Apify.

Cada um devolve os vídeos no mesmo formato, para o resto do sistema não saber de onde vieram:
  rede, id, criador, seguidores, link, data, views, curtidas, comentarios, envios, salvos,
  duracao, texto, video_url, capa_url

Quando o crédito de um acaba, ele levanta SemCredito, e a busca passa para o outro.
As respostas ficam guardadas por 12 horas em dados/cache: repetir a busca no mesmo dia não gasta.
"""
import hashlib, json, re, threading, time, urllib.error, urllib.parse, urllib.request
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


class SemPagina(ErroServico):
    """O Instagram não tem página de populares para essa palavra."""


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


_LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def data_do_reel(codigo: str) -> str:
    """O dia em que o Reel foi postado, calculado pelo código do link. A busca de populares não manda a data."""
    n = 0
    try:
        for c in codigo[:11]:
            n = n * 64 + _LETRAS.index(c)
    except ValueError:
        return ""
    return datetime.fromtimestamp(((n >> 23) + 1314220021721) / 1000, timezone.utc).date().isoformat()


def _reel(codigo: str, criador, views, texto, video_url, capa_url, **mais) -> dict:
    return {"rede": "instagram", "id": codigo, "criador": criador, "seguidores": None,
            "link": f"https://www.instagram.com/reel/{codigo}/", "data": data_do_reel(codigo),
            "views": views or 0, "curtidas": 0, "comentarios": 0, "envios": 0, "salvos": 0, "duracao": 0,
            "texto": (texto or "")[:1500], "video_url": video_url, "capa_url": capa_url, **mais}


def _texto(t) -> str:
    """O leitor do TikTok às vezes manda o emoji escrito como código (\\ud83c\\udf57)."""
    t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t or "")
    return t.encode("utf-16", "surrogatepass").decode("utf-16", "ignore")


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
        self.sugeridos: dict[str, list] = {}  # o que o Instagram sugere para cada palavra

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
            if e.code == 404 and "popular" in caminho:
                raise SemPagina("o Instagram não tem página de populares para esta palavra")
            if e.code == 404 and "user/reels" in caminho:
                raise ErroServico("perfil não encontrado: confira o @")
            if e.code in (401, 403):
                raise ErroServico(f"ScrapeCreators recusou a chave (HTTP {e.code}). Confira a chave no .env.")
            raise ErroServico(f"ScrapeCreators HTTP {e.code}: {corpo}")
        except urllib.error.URLError as e:
            raise ErroServico(f"Sem conexão com o ScrapeCreators: {e.reason}")
        except TimeoutError:
            raise ErroServico("O ScrapeCreators demorou demais para responder. Tente de novo.")
        if d.get("credits_remaining") is not None:
            anotar_servico(self.nome, creditos=d["credits_remaining"])
        _guardar(nome, d)
        return d

    def reels_do_criador(self, criador: str, dias: int, paginas: int = 1) -> list[dict]:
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
                    "data": _data(m.get("taken_at")) or data_do_reel(m.get("code") or ""),
                    "views": m.get("play_count") or m.get("view_count") or 0,
                    "curtidas": m.get("like_count") or 0,
                    "comentarios": m.get("comment_count") or 0,
                    "envios": m.get("reshare_count") or 0,
                    "salvos": 0,
                    "duracao": round(m.get("video_duration") or 0),
                    "texto": ((m.get("caption") or {}).get("text") or "")[:1500],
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
                "texto": (v.get("desc") or "")[:1500],
                "video_url": _primeiro((video.get("play_addr") or {}).get("url_list") or []),
                "capa_url": _imagem((video.get("cover") or {}).get("url_list") or [], (video.get("origin_cover") or {}).get("url_list") or []),
            })
        return saida

    def populares(self, palavra: str, paginas: int) -> list[dict]:
        """Os Reels populares de um assunto, de qualquer perfil e de qualquer data, com as visualizações reais."""
        saida, cursor = [], None
        for _ in range(paginas):
            q = {"query": palavra}
            if cursor:
                q["cursor"] = cursor
            d = self._pedir("/v1/instagram/search/popular", q)
            if not cursor:
                self.sugeridos[palavra] = d.get("suggested_terms") or []
            for r in d.get("posts") or []:
                if r.get("shortcode") and r.get("video_url"):
                    saida.append(_reel(r["shortcode"], (r.get("owner") or {}).get("username"), r.get("play_count"),
                                       r.get("caption"), r["video_url"], r.get("display_url")))
            cursor = d.get("cursor")
            if not d.get("has_more") or not cursor:
                break
        return saida

    def recentes(self, palavra: str, regiao: str, dias: int, paginas: int = 1) -> list[dict]:
        """Os Reels recentes de um assunto. As visualizações vêm menores que as reais: numero_real() corrige."""
        q = {"query": palavra, "date_posted": "last-week" if dias <= 7 else "last-month"}
        if regiao == "BR":
            q |= {"region": "BR", "language": "pt"}
        achados = []
        for n in range(1, paginas + 1):
            pagina = self._pedir("/v2/instagram/reels/search", {**q, "page": n}).get("reels") or []
            achados += pagina
            if len(pagina) < 10:
                break
        return [_reel(r["shortcode"], (r.get("owner") or {}).get("username"), r.get("video_view_count") or r.get("video_play_count"),
                      r.get("caption"), r.get("video_url"), r.get("thumbnail_src") or r.get("display_url"),
                      comentarios=r.get("comment_count") or 0, curtidas=r.get("like_count") or 0,
                      duracao=round(r.get("video_duration") or 0), aproximado=True)
                for r in achados if r.get("shortcode")]

    def numero_real(self, v: dict) -> None:
        """Troca as visualizações aproximadas pelas reais."""
        d = self._pedir("/v1/instagram/post", {"url": v["link"]})
        m = (d.get("data") or {}).get("xdt_shortcode_media") or {}
        if m.get("video_play_count"):
            v["views"] = m["video_play_count"]
            v.pop("aproximado", None)


# ---------------------------------------------------------------- Apify

class Apify:
    nome = "apify"
    BASE = "https://api.apify.com/v2/acts"
    MINIMO = 0.5  # US$: abaixo disso o leitor do TikTok nem começa

    def __init__(self, chave: str):
        self.chave = chave

    def saldo(self) -> tuple[float, str] | None:
        """Quanto resta do crédito do mês, em dólar, e o dia em que ele renova (cada conta tem o seu)."""
        req = urllib.request.Request("https://api.apify.com/v2/users/me/limits", headers={"Authorization": f"Bearer {self.chave}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)["data"]
            resta = d["limits"]["maxMonthlyUsageUsd"] - d["current"]["monthlyUsageUsd"]
            fim = date.fromisoformat(d["monthlyUsageCycle"]["endAt"][:10])
            return round(resta, 2), (fim + timedelta(days=1)).isoformat()
        except (OSError, KeyError, TypeError, ValueError):
            return None

    def _sem_credito(self, volta: str) -> SemCredito:
        anotar_servico(self.nome, saldo_usd=0, bloqueado_ate=volta)
        return SemCredito(self.nome, f"O crédito grátis do mês acabou; volta em {volta}.")

    def _rodar(self, ator: str, entrada: dict) -> list:
        nome, d = _guardado({"s": self.nome, "a": ator, "e": entrada})
        if d is not None:
            return d
        saldo = self.saldo()
        if saldo:
            if saldo[0] < self.MINIMO:
                raise self._sem_credito(saldo[1])
            anotar_servico(self.nome, saldo_usd=saldo[0], renova_em=saldo[1])
        url = f"{self.BASE}/{ator}/run-sync-get-dataset-items?{urllib.parse.urlencode({'token': self.chave, 'timeout': 280})}"
        req = urllib.request.Request(url, data=json.dumps(entrada).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)
        except urllib.error.HTTPError as e:
            corpo = e.read().decode("utf-8", "replace")[:400]
            if "monthly" in corpo.lower() and "usage" in corpo.lower():
                # Sem saber o dia da renovação, tenta de novo amanhã.
                raise self._sem_credito(saldo[1] if saldo else (date.today() + timedelta(days=1)).isoformat())
            if e.code == 401:
                raise ErroServico("O Apify recusou o token (HTTP 401). Confira o token no .env.")
            raise ErroServico(f"Apify HTTP {e.code}: {corpo}")
        except urllib.error.URLError as e:
            raise ErroServico(f"Sem conexão com o Apify: {e.reason}")
        except TimeoutError:
            raise ErroServico("O Apify demorou demais para responder. Tente de novo.")
        if isinstance(d, dict) and d.get("error"):
            raise ErroServico(f"Apify: {d['error']}")
        anotar_servico(self.nome, bloqueado_ate=None)
        _guardar(nome, d)
        return d

    def reels_do_criador(self, criador: str, dias: int, paginas: int = 1) -> list[dict]:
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
                "data": _data(m.get("timestamp")) or data_do_reel(codigo),
                "views": m.get("videoPlayCount") or m.get("videoViewCount") or 0,
                "curtidas": m.get("likesCount") or 0,
                "comentarios": m.get("commentsCount") or 0,
                "envios": m.get("sharesCount") or 0,
                "salvos": 0,
                "duracao": round(m.get("videoDuration") or 0),
                "texto": (m.get("caption") or "")[:1500],
                "video_url": m.get("videoUrl"),
                "capa_url": m.get("displayUrl"),
            })
        return saida

    def tiktok_palavra(self, palavra: str, regiao: str, dias: int) -> list[dict]:
        itens = self._rodar("clockworks~tiktok-scraper", {
            "searchQueries": [palavra],
            "resultsPerPage": 15,
            # O filtro custa um pouco por vídeo, mas sem ele quase tudo vem antigo e o crédito se perde.
            "videoSearchDateFilter": "PAST_24_HOURS" if dias <= 1 else "PAST_WEEK" if dias <= 7 else "PAST_MONTH",
            "shouldDownloadVideos": False,
            "shouldDownloadCovers": False,
            "shouldDownloadSubtitles": False,
            "shouldDownloadSlideshowImages": False,
        })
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
                "texto": _texto(v.get("text"))[:1500],
                "video_url": None,
                "capa_url": meta.get("coverUrl") or meta.get("originalCoverUrl"),
            })
        return saida

    def populares(self, palavra: str, paginas: int) -> list[dict]:
        itens = self._rodar("apify~instagram-search-scraper", {
            "search": palavra,
            "searchType": "popular",
            "searchLimit": min(10 * paginas, 40),
        })
        if itens and itens[0].get("error") == "no_items":
            raise SemPagina("o Instagram não tem página de populares para esta palavra")
        return [_reel(r["shortCode"], r.get("ownerUsername"), r.get("videoPlayCount"), r.get("caption"), r["videoUrl"],
                      r.get("displayUrl"), comentarios=r.get("commentsCount") or 0, curtidas=max(r.get("likesCount") or 0, 0),
                      duracao=round(r.get("videoDuration") or 0))
                for r in itens if r.get("shortCode") and r.get("videoUrl")]

    # O Apify não tem busca por período: os recentes dele já vêm entre os populares.
    def recentes(self, palavra: str, regiao: str, dias: int, paginas: int = 1) -> list[dict]:
        return []

    def numero_real(self, v: dict) -> None:
        pass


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
        self.trava = threading.Lock()

    def atualizar_saldo(self) -> None:
        """Depois da busca, anota quanto sobrou no Apify. O ScrapeCreators já informa a cada leitura."""
        for s in self.lista:
            if s.nome == "apify" and (saldo := s.saldo()):
                anotar_servico("apify", saldo_usd=saldo[0], renova_em=saldo[1])

    @property
    def atual(self) -> str:
        return self.lista[0].nome if self.lista else ""

    def chamar(self, metodo: str, *args, **kw):
        while self.lista:
            try:
                s = self.lista[0]
            except IndexError:
                break
            try:
                r = getattr(s, metodo)(*args, **kw)
                self.usados.add(s.nome)
                return r
            except SemCredito as e:
                with self.trava:  # outra leitura ao mesmo tempo pode já ter trocado
                    if self.lista and self.lista[0] is s:
                        print(f"  {e} Passando para o próximo serviço.", flush=True)
                        self.lista.pop(0)
        raise SystemExit("Os créditos dos serviços acabaram. Veja skill/referencias/servicos.md.")
