# Do assunto ao roteiro

A pessoa escolhe um assunto na busca (ou chega com uma ideia dela). A IA transforma isso num roteiro que prende, e só depois vem a gravação.

**Antes de usar este guia, rode `python sistema/situacao.py` e veja a linha "Roteiro".** Se ela aponta para o guia de um editor de vídeo que a pessoa já tem, siga aquele, e não este: um guia só por pasta, para as correções dela não ficarem divididas.

## O que já vem da busca

Cada assunto do banco traz por que o original deu certo, o que modelar, o ângulo para o perfil e um gancho. Comece por eles e leia a transcrição do original (`dados/transcricoes/`).

- **Modele a estrutura, nunca as frases.** A ordem das partes, o tipo de abertura e o ritmo vêm do original. As palavras, o exemplo e a opinião são da pessoa.
- **O original não é prova.** Confira na fonte o que ele afirma antes de repetir.
- **O gancho da busca é um ponto de partida:** ele entra como um dos três.

## Uma frase basta

A pessoa pode mandar só uma frase ("quero um vídeo sobre por que o bolo murcha quando sai do forno") e você escreve o roteiro inteiro. **Não devolva um questionário.** Decida você o ângulo, o gancho, a duração, o formato, o tom e o pedido final, e mostre tudo pronto no roteiro ("O que entregar à pessoa", abaixo): é mais fácil para ela corrigir um roteiro do que responder perguntas.

Pergunte só o que é indispensável e não dá para decidir nem conferir sozinho, uma pergunta por vez:

- **um dado que só ela tem:** o resultado do teste dela, o número do cliente dela, o preço do produto dela (resultado da pessoa nunca é inventado);
- **numa conversa entre dois personagens, quem conversa,** se ela não disse;
- **na Série, se o protagonista é homem ou mulher,** só se a história precisar marcar.

Para quem é, o nicho e o que ela quer que o público faça no fim saem do que você já sabe dela (`dados/ficha.json`, os roteiros anteriores) ou do próprio assunto. Sem isso, escolha o mais provável e diga numa linha no roteiro ("escrevi para quem já vende bolo em casa; se o seu público é outro, eu ajusto").

Vale para os dois casos: o roteiro que ela vai gravar falando para a câmera e a narração para um vídeo sem rosto.

## Antes de escrever

1. **Entenda a ideia em uma frase:** sobre o que é, para quem é, e o que a pessoa quer que quem assiste faça no fim (seguir, comentar, comprar). O que faltar, decida e diga no roteiro; pergunte só o indispensável ("Uma frase basta", acima).
2. **Ache o ângulo, o que faz o vídeo não ser mais um:** uma peça concreta (um número, um resultado, um caso), uma opinião contra o que todo mundo do nicho repete, ou uma surpresa que é o próprio assunto. Responda numa linha: **por que alguém mandaria este vídeo para outra pessoa?** Sem resposta, o ângulo ainda está fraco: proponha outro antes de escrever.
3. **O teste do genérico.** Se uma resposta for sim, troque o ângulo (melhorar o texto não resolve):
   - É o tema que todo mundo do nicho já fez do mesmo jeito? (Assunto que está em alta agora é exceção.)
   - É "tinha o problema X, a solução Y resolveu tudo", sem preço, porém ou efeito colateral?
   - O problema está exagerado, ou a solução é empurrada para tudo?
   - A história tem furo? Procure o que o público vai achar: se a pessoa já fazia X, por que não fazia Y?
4. **Confira os fatos.** Número, ferramenta, preço, resultado: da fonte, com a data. O que não deu para conferir fica de fora ou vai como dúvida para a pessoa. Resultado da própria pessoa é dela: nunca invente número nem depoimento.

## O esqueleto, antes das frases

Uma batida por linha. Entre cada par de batidas tem que caber "portanto" ou "mas"; se só cabe "e então", falta tensão.

- **Explica algo** (uma dica, um método, uma ferramenta, um teste): gancho → o que é, para quem → como funciona, com o exemplo mais forte cedo → uma virada ou pergunta nova no meio ("aí ele quis saber...") → **a conclusão dita com todas as letras** ("ou seja: ...") → o pedido, que sai da conclusão.
- **Lista** (3 ferramentas, 5 erros): cada item com o nome e o efeito concreto numa frase, com pelo menos um detalhe que a pessoa não sabia. Prometeu 3, entrega 3.
- **História** (um caso, uma série): o gancho já no conflito, no meio da cena; um acontecimento que muda a situação; a cena fecha e a pergunta maior fica aberta. Série em episódios: ver "Série" abaixo.

## O gancho

- **O assunto está na primeira frase.** Sem "oi", sem nome, sem "neste vídeo", sem contexto antes.
- **Dá uma peça e esconde a que completa:** a pessoa sabe um pedaço e quer o resto. "Isso mudou tudo" não dá peça nenhuma; entregar o resultado no gancho mata a curiosidade no segundo 2.
- **A surpresa é o próprio assunto,** não um susto solto.
- **É uma promessa, e o vídeo paga do mesmo tamanho.** Prometeu "o teste", o teste aparece.
- **Escreva três ganchos de tipos diferentes** e escolha um. Os outros dois ficam no roteiro para a pessoa testar depois. Para quem explica: peça concreta, opinião contra o senso comum, pergunta que o público já se faz. **Na ficção:** o conflito no meio da cena ("faz vinte minutos que ele late; de repente, para"), um detalhe que não devia estar ali, e a pergunta que a escolha do fim vai fazer ("você abria a porta?").
- **O que aparece na tela nos primeiros 2 segundos** também faz parte do gancho: o texto no topo e a imagem.

## Do gancho ao fim

- **Cada frase traz algo novo.** O teste do corte: se a frase sai e nada se perde, ela sai. Sem repetir a mesma ideia em frases vizinhas.
- **Nenhum passo deduzido:** quem escreve sabe a conclusão e pula passos. Leia como quem não sabe. Termo técnico só se o público entende pelo resto da frase.
- **O melhor não fica só para o fim:** o exemplo mais forte aparece cedo ou no meio.
- **Não esconde à toa:** o que fica para depois fica porque precisa de contexto, não só para prender.
- **O porém ajuda, não derruba:** o limite vem como "para quem serve e como usar bem", e não como denúncia.
- **Útil sem ensinar tudo:** cada item traz um detalhe que a pessoa não sabia; o passo a passo completo é do produto ou da aula da pessoa, não do vídeo.

## O fim e o pedido

- **Um pedido só:** ou comenta, ou segue, ou manda para alguém. Nunca dois.
- **O pedido sai da conclusão** e não descreve o vídeo. "Manda pra aquele amigo que [o tipo de gente que a lição ajuda]" é melhor que "me segue que eu trago mais vídeos assim".
- **"Comenta PALAVRA que eu te mando"** vale quando a pessoa recebe algo de verdade no Direct (um link, um prompt, uma lista), por uma automação de mensagens. Pedido de comentário em troca de nada é punido pelas redes. **A escolha da série é outra coisa:** "comenta 1 ou 2, a maioria decide o próximo" vale porque o comentário muda de verdade o episódio seguinte (e só vale se o próximo for mesmo feito com a mais votada).
- **Não promete o que não vai cumprir:** "amanhã eu mostro" só se o vídeo de amanhã existir.
- **O vídeo acaba logo depois do pedido.** Sem despedida.

## Série

Para história em episódios:

- **Cada episódio se entende sozinho:** o feed entrega o episódio 5 para quem não viu o 1. Logo depois do gancho, uma linha de 2 a 3 s que situa ("dia 5, a água acabou").
- **Um acontecimento novo por episódio,** que muda a situação; não só texto novo.
- **O que ameaça nasce do que a história já mostrou.** Coincidência pode meter o personagem em encrenca, nunca tirar.
- **O mundo real funciona:** sem luz não há internet, elevador nem bomba d'água. Listar cada objeto e serviço da cena e conferir.
- **Personagens agem como gente daquele lugar.** Quem já apareceu não é explicado de novo: basta o nome. Primeira vez é "um", depois é "o".
- **Escolha nos comentários:** as duas opções possíveis naquele momento, as duas com risco já mostrado, pesando parecido. Se quase todo mundo escolheria a mesma, troque. A escolha muda de verdade o próximo episódio.
- **Os três primeiros episódios** decidem se a pessoa segue a série: capriche neles.
- **O episódio 1** não tem "o que a maioria escolheu": no lugar, uma linha que situa o mundo (quem, onde, o que falta), logo depois do gancho.
- **Um recurso que acaba** (bateria, água, comida, dinheiro) dá prazo à série. Se a ideia não tiver um, proponha.
- **O "você" da narração:** pergunte se o protagonista é homem ou mulher; sem resposta, escreva sem marcar ("primeira noite sem ninguém em casa", e não "sozinho").

## Conversa entre dois personagens

Para vídeo em que dois personagens conversam (a pessoa e a IA, dois bonecos):

- **Quem conversa:** se ela não disse, pergunte antes de escrever, numa linha e com o padrão sugerido. Os dois lados são escolha da pessoa: ela com outro boneco (um cliente, um chefe, um amigo), com um bicho ou objeto que fala (um gato, um robô), ou dois personagens sem ela. Cada personagem ganha o seu `[nome]` nas falas e a sua voz.

- **Tem que parecer conversa de verdade.** Cada fala responde à anterior, e a conversa anda pelas perguntas e reações de quem não sabe. "Um, faça isso; dois, faça aquilo" serve para vídeo falado; numa conversa, os dois viram apresentadores. A numeração, se ajudar, vai nos cartões da tela.
- **Ninguém muda de assunto sozinho:** quem explica só passa para o próximo ponto porque o outro perguntou ou reagiu.
- **Os dois trazem algo:** quem pergunta tem palpite errado, objeção, hábito confessado e reação. Fala que só dá a deixa ("Quero", "Só isso?") sai.
- **Leia as falas em voz alta, as duas vozes.** Se não soar como duas pessoas conversando, reescreva.

## Sem cara de IA

- **Escreva como a pessoa fala:** frases curtas, palavras do dia a dia ("tô", "pra", "a gente", "aí"). Se ela grava, peça a transcrição de um vídeo dela para imitar o ritmo.
- **Número exato e cena concreta** no lugar de adjetivo: "3 meses" convence, "faz tempo" não.
- **Fora:** abertura que anuncia ("olha só", "a verdade é que", "você sabia que", "neste vídeo"), palavras de propaganda ("incrível", "poderoso", "revolucionário", "transformar", "alavancar"), trios forçados ("rápido, simples e barato"), frase de efeito fechando cada bloco, travessão.
- **Leia em voz alta.** O que trava na boca sai.

## Duração

De 60 a 90 s é um bom alvo (uns 150 a 220 palavras faladas), com uma condição: nenhuma frase que sai sem perda. Vídeo de lista ou teste rápido fica bem em 40 a 60 s. História em episódio vai de 1 a 2 min.

## Conferir antes de mostrar

Responda cada pergunta citando a frase do roteiro. Uma das cinco primeiras com "não" volta para o passo que causou:

1. O assunto está na primeira frase, e o gancho tem uma peça concreta ou uma opinião contra o senso comum, sem entregar a resposta?
2. A promessa do gancho é paga, do mesmo tamanho? (Apontar a linha.) Na série, a pergunta da cena é paga; o mistério maior pode ficar aberto para os próximos episódios.
3. Não há furo de lógica nem de mundo real?
4. Dá para apontar começo, meio e fim, com uma conclusão clara antes do pedido? (Na série: a cena fecha e a escolha fica aberta.)
5. Há um pedido só, que nasce da conclusão?
6. Cada frase passa no teste do corte, e nenhum passo depende de o público deduzir sozinho?
7. Há uma virada ou pergunta nova no meio?
8. O texto lido em voz alta não trava, e não tem nenhuma das marcas de IA acima?
9. A legenda do post é uma linha só, de até uns 70 caracteres, ligada ao vídeo?
10. Na série: as duas opções dividem de verdade? Imagine dez pessoas escolhendo: se oito ou mais vão na mesma, não é escolha. **A opção segura (trancar, escorar, esperar) quase sempre ganha**, a não ser que custe alguma coisa que dói (alguém do lado de fora precisando de ajuda, um prazo, um recurso acabando). No teste do sítio, "abrir para o que pode não ser o cachorro" contra "escorar a porta com a mesa" foi óbvio: todo mundo escoraria.
11. Na série: entre o problema e as opções há um respiro (uma pausa, uma imagem da situação), para a escolha não chegar de supetão?

## O que entregar à pessoa

Numa mensagem, para ela ler de uma vez:

- **De onde veio o ângulo** e por que alguém mandaria o vídeo a outra pessoa, numa linha.
- **O gancho escolhido** (a fala, o texto no topo, o que aparece na tela) e os outros dois para testar.
- **O roteiro dividido** em começo, meio, fim e pedido (ou em cenas, na série), com a fala entre aspas e, ao lado, o que aparece na tela em cada trecho.
- **A legenda do post,** uma linha.
- **O formato sugerido, numa linha,** pelo que o vídeo pede: ela falando para a câmera, a tela gravada, só a voz com imagens. Ela confirma junto com o roteiro.
- **Para gravar:** o que ela precisa preparar antes (prints, a tela gravada, o resultado do teste, o objeto na mão).

Guarde o roteiro aprovado em `roteiros/NOME.md`, na pasta que o `situacao.py` mostra em "aprovados", e passe o assunto para Usado: `python sistema/assuntos.py status ID Usado`.

## Aprender com cada roteiro

Quando a pessoa recusar ou corrigir um roteiro, entenda o porquê (a correção costuma apontar um problema maior que a frase marcada) e escreva a regra em `dados/meu-roteiro.md`, com a data e as palavras dela. Leia esse arquivo antes de cada roteiro novo: os erros que ela já apontou não voltam. Quando a regra dela bater com uma regra deste guia, vale a dela.
