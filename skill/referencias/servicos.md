# Os serviços de busca

A busca usa dois serviços para ler o Instagram e o TikTok, e a pessoa pode ter os dois. Quando o
crédito de um acaba, a busca passa sozinha para o outro e avisa.

| | ScrapeCreators | Apify |
|---|---|---|
| Conta nova | 100 créditos, sem cartão | Crédito grátis todo mês, sem cartão |
| Crédito extra grátis | Até 1.200, pelo painel (veja abaixo) | Não tem |
| Depois do grátis | Pacotes de crédito, pagos uma vez, que não vencem | Plano pago, ou espera o mês seguinte |
| Faz | Tudo, inclusive descobrir criadores pelo Instagram | Busca semanal e radar. Para descobrir criadores, só pelo TikTok |

**Na busca, o ScrapeCreators vai primeiro.** No mês em que o grátis do Apify acaba, a busca fica só
com o ScrapeCreators até o mês virar. Os preços e o crédito grátis são dos sites e podem mudar.
Na dúvida, confira na página de preços de cada um.

## ScrapeCreators

Diga para a pessoa:

1. Entrar em **scrapecreators.com** e criar a conta (pode ser com o Google).
2. No painel, copiar a **API Key** e colar aqui na conversa.
3. Ainda no painel, pegar os créditos extras de graça: 100 por responder como conheceu o serviço,
   100 por dar uma estrela no GitHub deles e 1.000 por uma avaliação no G2.

Com a chave na conversa, rode:

```
python sistema/chave.py scrapecreators A_CHAVE
```

O comando confere a chave, mostra o saldo e grava no `.env`. Depois disso, não repita a chave.

**Quanto gasta:** 1 crédito por página de resultado.

- A busca semanal gasta até 3 créditos por criador e 1 por palavra. Com 10 criadores e 8
  palavras, são uns 38 créditos.
- O radar gasta 1 crédito por palavra.
- Repetir a mesma busca no mesmo dia não gasta nada.

Avise quando o saldo ficar abaixo de 100.

## Apify

Diga para a pessoa:

1. Entrar em **apify.com** e criar a conta grátis (pode ser com o Google).
2. Ir em **Settings → API & Integrations** e copiar o **Personal API token**.
3. Colar aqui na conversa.

Com o token, rode:

```
python sistema/chave.py apify O_TOKEN
```

O comando confere o token, mostra a conta e o plano e grava no `.env`.

**Como gasta:** o Apify cobra por resultado lido (cada Reel ou vídeo), descontado do crédito grátis
do mês. Ficha com muitos criadores gasta mais. Quando o crédito do mês acaba, o Apify bloqueia até
o mês seguinte. A busca anota isso e não tenta de novo até a data.

## Quando os dois acabam

A busca para e avisa. A pessoa tem três caminhos:

- esperar o mês virar, para o Apify voltar;
- comprar crédito no ScrapeCreators;
- diminuir a ficha (menos criadores ou menos palavras), para gastar menos por busca.
