# Os serviços de busca

O **ScrapeCreators é o principal**, e o **Apify é a reserva**. Quando o crédito do primeiro acaba, a
busca passa sozinha para o outro e avisa.

| | ScrapeCreators | Apify |
|---|---|---|
| Conta nova | 100 créditos, sem cartão | US$ 5 de crédito grátis todo mês, sem cartão |
| Crédito extra grátis | Até 1.200, pelo painel (veja abaixo) | Não tem |
| Depois do grátis | Pacotes de crédito, pagos uma vez, que não vencem | Plano pago, ou espera o crédito renovar |
| Faz | Tudo | O Instagram. O TikTok fica de fora, para o crédito render |

Os preços e o crédito grátis são dos sites e podem mudar. Na dúvida, confira na página de preços de
cada um.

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

**Quanto gasta** (medido em dezembro de 2026, com 8 palavras e 10 criadores):

| Busca | Créditos |
|---|---|
| Completa, uma por semana | uns 55 |
| Rápida | uns 30 |
| Procurar criadores, uma por mês | até 32 |
| Testar palavras | 1 por palavra boa; a fraca não gasta |

O primeiro dia inteiro (testar palavras, criadores e a primeira busca) gastou 76 créditos num teste.
Com os 1.300 créditos grátis, dá para uns 5 meses de busca semanal. Só com os 100 da conta nova, dá
para o primeiro dia e quase mais nada: por isso os extras importam. Repetir a mesma busca no mesmo dia não gasta nada.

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

**Quanto gasta:** o Apify cobra por resultado lido, descontado do crédito grátis do mês. Uma busca
completa gasta uns US$ 1,30, então o crédito do mês dá para umas 3. Ficha com mais criadores ou mais
palavras gasta mais.

**O crédito renova num dia próprio de cada conta**, que pode não ser o dia 1º. A busca anota o
saldo e esse dia, e `python sistema/situacao.py` mostra os dois. Quando o saldo não dá para mais uma
leitura, a busca para de usar o Apify e volta sozinha depois da renovação.

## Quando os dois acabam

A busca para e avisa. A pessoa tem três caminhos:

- esperar o crédito do Apify renovar, no dia que a busca mostra;
- comprar crédito no ScrapeCreators;
- diminuir a ficha (menos criadores ou menos palavras), para gastar menos por busca.
