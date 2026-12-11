# A ficha do perfil

A ficha fica em `dados/ficha.json` e diz o que a busca procura. Ela é montada uma vez e pode ser
mudada quando a pessoa quiser.

```json
{
 "perfil": "arroba do perfil, sem o @",
 "nicho": "do que o perfil fala, numa frase",
 "publico": "para quem ele fala",
 "vende": "o que o perfil vende, se vende alguma coisa",
 "videos_por_semana": 7,
 "palavras": {
  "pt": ["4 palavras em português"],
  "en": ["4 palavras em inglês"]
 },
 "criadores": ["arroba1", "arroba2"],
 "minimo_views": 10000
}
```

## Como montar

**1. Conversa curta.** Pergunte só o que não dá para deduzir, de preferência numa mensagem só:

- o @ do perfil;
- do que ele fala e para quem;
- se vende alguma coisa;
- quantos vídeos posta por semana;
- se já acompanha criadores do nicho. Se acompanha, pegue os @ do Instagram.

**2. Palavras.** Proponha 4 palavras em português e 4 em inglês. São o que alguém digitaria para
achar vídeos do nicho, como `receita fit`, `marketing digital` e `fitness recipes`. Cada palavra
precisa ser:

- curta e concreta;
- específica do nicho. Palavra genérica demais traz vídeo de tudo.

Grave a ficha com as palavras e os criadores que a pessoa já deu.

**3. Descobrir criadores.** Rode `python sistema/buscar.py descobrir`. Ele leva uns 5 minutos:
avise a pessoa antes. O comando busca as palavras e lista quem mais se destacou no Instagram e no
TikTok, com o texto do melhor vídeo de cada um. Julgue pelo texto se o criador é do nicho, e não
pelo nome do perfil. Proponha para a ficha:

- **Instagram:** de 8 a 15 criadores do mesmo nicho, com vídeos fortes, de preferência alguns
  daqui e alguns de fora. A busca semanal lê os Reels desses criadores.
- **TikTok:** não precisa de criador, porque o TikTok entra pelas palavras. Se um criador do
  TikTok também tem Instagram, ele pode entrar na lista.

Corte quem não é do nicho, perfil de loja, de marca ou de notícia genérica, e quem aparece por
acaso numa palavra ambígua. A pessoa aprova a lista, e você grava editando o `dados/ficha.json`.

Depois da primeira busca semanal, confira a ficha. Um criador que só trouxe vídeo fora do nicho
(outra língua, outro assunto) sai da ficha, e você avisa a pessoa em uma linha.

**`minimo_views`:** é o mínimo de visualizações para um vídeo do TikTok entrar no ranking. O padrão
é 10 mil. Em nicho pequeno, em que quase nada passa disso, baixe para 3 mil. Em nicho grande,
suba para 30 mil.

## Mudar depois

Edite o `dados/ficha.json` com o que a pessoa pedir e mostre em uma linha o que mudou. A próxima
busca já usa a ficha nova.

Quando um criador do TikTok aparece forte em várias buscas, sugira acrescentar o Instagram dele à
lista.
