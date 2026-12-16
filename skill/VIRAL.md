# Viral IA: achar o que está viralizando no seu nicho

Este é o roteiro. Quem lê é você, a IA. Do outro lado está alguém que cria conteúdo e quer saber
sobre o que postar. Essa pessoa pode nunca ter aberto um terminal. Os comandos você mesmo roda;
ela só conversa.

Funciona igual no Claude Code, no Codex e no Gemini CLI.

---

## O que você vai entregar

1. **O que estourou no nicho, aqui e lá fora.** O Instagram vem primeiro, porque é lá que as pessoas
   compram:
   - os Reels mais vistos do assunto no último mês, seja quem for o criador;
   - os Reels que passaram muito da média dos criadores que ela acompanha;
   - como complemento, o TikTok e os assuntos que funcionam o ano todo.
2. **Assuntos prontos para virar vídeo.** Cada um vem com quatro coisas: por que o original deu
   certo, o que modelar, o ângulo para o perfil dela e uma sugestão de gancho.
3. **Uma tela no navegador** com os assuntos em cartões. Nela a pessoa escolhe, descarta e marca o
   que já usou.
4. **O roteiro** do assunto que ela escolher, pronto para gravar.

**O sistema está pronto na pasta `sistema/`, e você não o escreve.** Você roda os comandos, lê os
resultados, assiste aos vídeos pela transcrição e escreve as propostas e os roteiros.

**Onde rodar:** os comandos deste roteiro estão escritos a partir da pasta `viral-ia/` (a que tem
este `skill/`). Entre nela antes, ou ponha o caminho na frente (`python viral-ia/sistema/...`). A
exceção é o `comecar.py`, que roda da pasta em que você foi aberto. No Mac, se `python` não existir,
use `python3`.

## Isto já foi usado?

Rode `python sistema/situacao.py`. A saída mostra o que já está pronto: programas, chaves, ficha,
assuntos e a última busca.

- **Ficha pronta e assuntos no banco:** a pessoa está voltando. Não refaça nada. Diga em uma frase
  como estão as coisas (quantos assuntos propostos e escolhidos, quando foi a última busca) e
  pergunte o que ela quer: buscar de novo, ver os assuntos ou abrir a tela.
- **Falta alguma coisa:** siga a primeira vez, a partir do que falta.

---

## Regras que não se quebram

- **Número só da busca.** Visualizações e "vezes a média" vêm do ranking. Não estime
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

**Depois prepare a pasta**, uma vez, rodando da pasta em que você foi aberto:

```
python viral-ia/sistema/comecar.py
```

Ele deixa um aviso no `CLAUDE.md`, no `AGENTS.md` ou no `GEMINI.md` da pasta, para você achar este
roteiro na próxima conversa, sem apagar nada do que já está lá. Funciona em qualquer pasta: vazia,
a das notas dela ou a de um editor de vídeo.

Rode `python sistema/situacao.py` de novo e confira se tudo está "ok".

### 2. Conectar os serviços

A busca lê o Instagram e o TikTok por um destes dois serviços:

- **ScrapeCreators:** o principal. A conta nova vem com crédito grátis, e dá para ganhar mais.
- **Apify:** a reserva, com um pouco de crédito grátis todo mês.

Quando o crédito do primeiro acaba, a busca passa sozinha para o outro. Siga
[referencias/servicos.md](referencias/servicos.md): ele diz o que a pessoa faz em cada site e como
você grava a chave.

Comece pelo ScrapeCreators e **ajude a pessoa a pegar os créditos extras na mesma hora**: sem eles,
a conta nova dá só para o primeiro dia. O Apify pode ficar para depois, mas ofereça na mesma
conversa.

### 3. Montar a ficha do perfil

A ficha diz o que buscar. Siga [referencias/ficha.md](referencias/ficha.md). São três passos:

1. sete perguntas curtas;
2. as palavras de busca, testadas antes;
3. os criadores de referência, que a pessoa aprova.

### 4. Primeira busca e primeiras propostas

Rode a busca e siga "Como buscar" e "Como propor", abaixo. Ao terminar, abra a tela.

---

## Como buscar

A pessoa só diz "busca assuntos". Você roda:

```
python sistema/buscar.py
```

Ele escolhe sozinho. Se a última busca completa tem 7 dias ou mais, faz a completa; senão, faz a
rápida, que lê só o Instagram dos últimos 7 dias. Não explique essa diferença nem peça para ela
escolher. Se ela pedir uma busca grande antes da hora, rode `python sistema/buscar.py completa`.

**A completa leva uns 2 a 5 minutos.** Avise a pessoa antes de começar e rode em segundo plano se a
sua ferramenta deixar. Não rode de novo achando que travou.

A busca grava o ranking em `dados/buscas/DATA-MODO/ranking.md`. Leia esse arquivo inteiro:

- **O que estourou:** os Reels do assunto, seja quem for o criador. **A visualização alta já basta**,
  não importa o tamanho do perfil. "Mais de 100 mil" quer dizer que o número de verdade é maior.
  Conte também como sinal forte o mesmo assunto aparecendo com criadores diferentes.
- **Criadores de referência:** "Vezes" é quantas vezes o Reel passou a mediana do próprio criador. A
  partir de 3, o assunto puxou de verdade.
- **TikTok:** é complemento. Visualização lá é mais fácil e vende menos: use quando o assunto é forte
  e ainda não apareceu no Instagram.
- **Funciona o ano todo:** não é novidade. Serve para completar a semana e para nicho que muda pouco.

O fim do ranking mostra os créditos. Avise a pessoa quando estiverem acabando (veja
[referencias/servicos.md](referencias/servicos.md)). Repetir a busca no mesmo dia não gasta crédito.

**Uma vez por mês, reveja os criadores.** Quando a busca avisar "CRIADORES", entregue os assuntos
primeiro e depois ofereça: "quer que eu procure criadores novos do seu nicho?". Se ela quiser, siga o
passo 3 da [ficha](referencias/ficha.md).

**Transcreva no mesmo dia da busca**, porque o link do vídeo expira. Primeiro escolha os candidatos
pelo texto e pelos números: os que têm a ver com o nicho, uns 15 do Instagram e até 5 do TikTok.
Depois rode:

```
python sistema/transcrever.py ID ID ID
```

O ID é o código que aparece no link: no Instagram, o que vem depois de `/reel/`; no TikTok, o
número depois de `/video/`. Sem placa de vídeo, cada vídeo leva uns 20 segundos.

Cada vídeo ganha também 4 quadros, com o caminho no fim da transcrição. **Quando ela avisar "parece
música ou texto na tela"**, ou quando o texto parecer letra de música mesmo sem o aviso, abra os
quadros e leia o que aparece: o assunto está ali. Na proposta, diga que o vídeo não tem narração e
que a força dele está no visual e no texto na tela.

Se depois de cortar anúncio, marca e assunto genérico sobrarem poucos, transcreva mais uns 10.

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

## Do assunto ao roteiro

Quando a pessoa escolher um assunto na conversa, marque: `python sistema/assuntos.py status ID
Escolhido`. Se ela ainda não pediu o roteiro, ofereça; se já pediu, escreva direto. Se não houver a
transcrição do original em `dados/transcricoes/`, rode `python sistema/transcrever.py ID-DO-VIDEO`
antes; se o vídeo saiu do ar, siga só com a proposta.

**Existe um guia de roteiro só por pasta.**
Rode `python sistema/situacao.py` e olhe a linha "Roteiro": ela diz qual guia seguir, onde guardar os
roteiros aprovados e onde ficam as correções da pessoa.

- **Se a pasta tem um editor de vídeo com guia próprio,** é ele que escreve. Siga o guia dele com o
  assunto escolhido (por que deu certo, o que modelar, o ângulo, o gancho e a transcrição do
  original), e não abra o daqui. Assim as correções que ela já fez valem, e o roteiro segue direto
  para a edição.
- **Senão,** siga [referencias/roteiro.md](referencias/roteiro.md).

Se a pessoa já tinha correções guardadas em `dados/meu-roteiro.md` e depois instalou um editor, copie
essas regras para o arquivo de correções dele, uma vez.

Com o roteiro aprovado, passe o assunto para Usado: `python sistema/assuntos.py status ID Usado`.

## Mudar a ficha

A pessoa pode pedir para acrescentar um criador, uma palavra ou mudar o nicho. Edite
`dados/ficha.json` (veja [referencias/ficha.md](referencias/ficha.md)), e a próxima busca já usa
a mudança.

## Quando algo dá errado

Veja [referencias/problemas.md](referencias/problemas.md).
