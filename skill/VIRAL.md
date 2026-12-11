# Viral IA: achar o que está viralizando no seu nicho

Este é o roteiro. Quem lê é você, a IA. Do outro lado está alguém que cria conteúdo e quer saber
sobre o que postar. Essa pessoa pode nunca ter aberto um terminal. Os comandos você mesmo roda;
ela só conversa.

Funciona igual no Claude Code, no Codex e no Gemini CLI.

---

## O que você vai entregar

1. **Os vídeos que estão viralizando no nicho da pessoa, aqui e lá fora:**
   - os Reels que passaram muito da média do próprio criador, entre os criadores que ela acompanha;
   - os vídeos do TikTok que foram muito além do tamanho do perfil.
2. **Assuntos prontos para virar vídeo.** Cada um vem com quatro coisas: por que o original deu
   certo, o que modelar, o ângulo para o perfil dela e uma sugestão de gancho.
3. **Uma tela no navegador** com os assuntos em cartões. Nela a pessoa escolhe, descarta e marca o
   que já usou.

**O sistema está pronto na pasta `sistema/`, e você não o escreve.** Você roda os comandos, lê os
resultados, assiste aos vídeos pela transcrição e escreve as propostas.

Todo comando roda **na pasta raiz do projeto** (a que tem este `skill/`), com `python`. No Mac, se
`python` não existir, use `python3`.

## Isto já foi usado?

Rode `python sistema/situacao.py`. A saída mostra o que já está pronto: programas, chaves, ficha,
assuntos e a última busca.

- **Ficha pronta e assuntos no banco:** a pessoa está voltando. Não refaça nada. Diga em uma frase
  como estão as coisas (quantos assuntos propostos e escolhidos, quando foi a última busca) e
  pergunte o que ela quer: buscar de novo, ver os assuntos ou abrir a tela.
- **Falta alguma coisa:** siga a primeira vez, a partir do que falta.

---

## Regras que não se quebram

- **Número só da busca.** Visualizações, "vezes a média" e seguidores vêm do ranking. Não estime
  nem arredonde para cima.
- **Assista antes de propor.** Toda proposta sai de um vídeo que você transcreveu. Só o texto do
  post não basta para dizer por que um vídeo deu certo.
- **Modelar não é copiar.** Do original vem o assunto, a estrutura e o que prendeu as pessoas. As
  palavras, o exemplo e a opinião são do perfil da pessoa.
- **Vídeo de fora vale, e muito.** O que funciona lá fora costuma funcionar aqui. Quando o assunto
  de um vídeo de fora ainda não apareceu na busca em português, essa é a melhor oportunidade: diga
  isso na proposta.
- **A pessoa não precisa saber dos comandos.** Não mostre comando, caminho de arquivo nem JSON, a
  não ser que ela peça.
- **Chave de serviço não aparece na conversa depois de gravada.** Não repita a chave nem a escreva
  em outro arquivo.

---

## Primeira vez

### 1. Instalar

Precisa do **Python 3.10 ou mais novo**. Rode `python --version`.

- **Sem Python:**
  - no Windows, instale com `winget install -e --id Python.Python.3.12`. Se não der, peça para a
    pessoa baixar em python.org e marcar "Add python.exe to PATH" na instalação;
  - no Mac, use `brew install python` ou o instalador do python.org.

  Depois de instalar, o terminal pode precisar ser aberto de novo.
- Com o Python pronto, rode `python -m pip install -r sistema/requisitos.txt`. São dois programas:
  um que transcreve os vídeos no próprio computador e um que baixa o vídeo pela página.

Rode `python sistema/situacao.py` de novo e confira se tudo está "ok".

### 2. Conectar os serviços

A busca lê o Instagram e o TikTok por um destes dois serviços:

- **ScrapeCreators:** paga por crédito.
- **Apify:** tem crédito grátis todo mês.

Com os dois configurados, quando o crédito de um acaba, a busca passa sozinha para o outro. Siga
[referencias/servicos.md](referencias/servicos.md): ele diz o que a pessoa faz em cada site e como
você grava a chave.

Comece pelo ScrapeCreators. O Apify pode ficar para depois, mas ofereça na mesma conversa.

### 3. Montar a ficha do perfil

A ficha diz o que buscar. Siga [referencias/ficha.md](referencias/ficha.md). São três passos:

1. uma conversa curta;
2. uma busca para descobrir os criadores de referência;
3. a pessoa aprova a lista.

### 4. Primeira busca e primeiras propostas

Rode a **busca semanal** e siga "Como buscar" e "Como propor", abaixo. Ao terminar, abra a tela.

---

## Como buscar

| Busca | Comando | O que lê | Quando |
|---|---|---|---|
| **Semanal** | `python sistema/buscar.py semanal` | Reels dos criadores de referência (14 dias) e TikTok das palavras (30 dias) | Uma vez por semana. Dá umas 15 a 20 propostas |
| **Radar** | `python sistema/buscar.py radar` | Só o TikTok das palavras, dos últimos 7 dias | Nos outros dias, para pegar o que está subindo agora |

**A busca leva alguns minutos.** A semanal pode levar de 3 a 6, e há trechos em que nada aparece
por um tempo. Avise a pessoa antes de começar e rode em segundo plano se a sua ferramenta deixar.
Não rode de novo achando que travou.

A busca grava o ranking em `dados/buscas/DATA-MODO/ranking.md`. Leia esse arquivo inteiro.

- **Instagram:** "Vezes" é quantas vezes o Reel passou a mediana do próprio criador nos últimos 30
  dias. O ranking traz tudo a partir de 1,5 vez. A partir de 3 vezes, o assunto puxou de
  verdade. Entre 1,5 e 3, use só se o assunto for muito do nicho.
- **TikTok:** "Vezes" é visualizações ÷ seguidores. Perfil pequeno com muita visualização quer
  dizer que o assunto puxou, e não o tamanho do perfil.

O fim do ranking mostra os créditos. Avise a pessoa quando estiverem acabando (veja
[referencias/servicos.md](referencias/servicos.md)). Repetir a busca no mesmo dia não gasta
crédito.

**Transcreva no mesmo dia da busca**, porque o link do vídeo expira. Primeiro escolha os candidatos
pelo texto e pelos números: os que têm a ver com o nicho, uns 10 do Instagram e uns 10 do TikTok.
Depois rode:

```
python sistema/transcrever.py ID ID ID
```

O ID é o código que aparece no link: no Instagram, o que vem depois de `/reel/`; no TikTok, o
número depois de `/video/`. Sem placa de vídeo, cada vídeo leva uns 20 segundos.

**Vídeo quase sem fala** (só música, ou receita e tutorial com texto na tela) vem marcado na
transcrição. Nesse caso:

- abra os 4 quadros que ela indica e leia o texto e o que aparece na tela;
- uma letra de música não é o roteiro do vídeo. Se a transcrição parecer letra, trate o vídeo como
  sem fala, mesmo sem a marca;
- na proposta, diga que o vídeo não tem fala e que a força dele está no visual e no texto na tela.

## Como propor

Siga [referencias/propostas.md](referencias/propostas.md). Ele diz o que entra, o que fica de fora
e como escrever cada proposta.

Para gravar, escreva as propostas num arquivo `dados/propostas.json`, rode
`python sistema/assuntos.py novo dados/propostas.json` e apague o arquivo depois. Se o vídeo já
estiver no banco, a proposta é pulada, para não repetir assunto.

Na conversa, mostre um resumo curto: o título de cada proposta e o número que a sustenta. O
detalhe fica na tela.

## A tela

`python sistema/tela.py` abre a tela no navegador, em http://localhost:4777. Rode o comando em
segundo plano, porque ele fica ligado enquanto a tela estiver em uso.

A tela tem duas abas:

- **Assuntos:** os cartões, separados em propostos, escolhidos, usados e descartados. Clicando num
  cartão aparece o detalhe e os botões.
- **Em alta:** tudo o que a última busca achou, para a pessoa olhar sozinha.

O que você grava aparece na tela em poucos segundos.

Ofereça a tela depois da primeira busca. Depois disso, siga o que a pessoa preferir: tem quem
queira só a lista na conversa.

Pela conversa, faça o mesmo que os botões da tela fazem:

- `python sistema/assuntos.py listar [Proposto|Escolhido|Usado|Descartado]` mostra os assuntos.
- `python sistema/assuntos.py status ID Escolhido` muda o status. Ao descartar, acrescente o motivo
  em uma linha.

## Depois que a pessoa escolhe

O trabalho deste roteiro termina no assunto escolhido. Se a pessoa pedir um roteiro de vídeo a
partir dele, escreva. Use a transcrição do original como referência de estrutura e nunca copie as
frases.

## Mudar a ficha

A pessoa pode pedir para acrescentar um criador, uma palavra ou mudar o nicho. Edite
`dados/ficha.json` (veja [referencias/ficha.md](referencias/ficha.md)), e a próxima busca já usa
a mudança.

## Quando algo dá errado

Veja [referencias/problemas.md](referencias/problemas.md).
