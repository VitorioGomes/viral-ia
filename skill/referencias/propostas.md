# Como escolher e escrever as propostas

## O que fica de fora

- O que não tem a ver com o nicho nem com o que o perfil vende.
- Esquete, meme ou vídeo que só funciona por causa da pessoa que aparece nele: o carisma do
  criador não se modela.
- Polêmica vazia, fofoca e vídeo que depende de uma piada interna do criador.
- Anúncio e publi: a visualização foi comprada, não conquistada. A busca já tira os que o criador
  marcou, mas há propaganda sem aviso: se no meio do vídeo ele vende um aplicativo ou um produto de
  outra marca, corte. Vídeo de perfil de marca só entra quando o conteúdo ensina ou conta algo útil,
  e não quando mostra o produto dela.
- O que já está no banco, em qualquer status. O ranking marca esses vídeos com "Já no banco".
- O assunto genérico, que qualquer perfil do nicho poderia postar igual ("5 dicas de…" sem nada
  de novo).

## O que entra

- **O que foi muito visto no Instagram, agora.** Um Reel do nicho com centenas de milhares de
  visualizações no último mês estourou, seja o perfil grande ou pequeno. É a fonte principal: a maior
  parte das propostas sai daqui.
- **Muitas vezes a média,** entre os criadores de referência: de 3 vezes para cima é forte, e de 10
  para cima é muito forte.
- **TikTok, só para completar:** no máximo umas 3 propostas, de assunto que ainda não está no
  Instagram.
- **O que funciona o ano todo,** para completar a semana: no máximo umas 3, e diga no "por que deu
  certo" que não é novidade.
- **O mesmo assunto em mais de uma fonte.** Quando ele aparece no Instagram e no TikTok, ou com
  mais de um criador, a chance é maior.
- **De fora e ainda não chegou aqui.** É a melhor oportunidade: escreva isso no "Por que deu
  certo".
- **Daqui, sempre que houver.** Se a maior parte do que estourou é de fora, garanta umas 4 ou 5
  propostas de vídeos brasileiros, mesmo com números menores, e diga à pessoa por que vieram tantos
  de fora.
- **Variedade.** Não ponha várias propostas do mesmo criador nem do mesmo formato.

Na busca completa, entregue de 15 a 20 propostas, ou umas 3 vezes o número de vídeos por semana da
ficha, o que for menor. Na rápida, só o que for muito fora da curva e ainda não estiver no banco.
Marque essas como `"urgente": true`. Dia sem nada forte não gera proposta, e tudo bem.

## Cada proposta

```json
{
 "video": "ID do vídeo, como está no link",
 "titulo": "O assunto, do jeito que a pessoa falaria",
 "por_que": "O número e o que fez o vídeo prender",
 "o_que_modelar": "A estrutura, o formato, o tipo de abertura e o pedido no fim",
 "angulo": "Como esse assunto fica no perfil dela: o exemplo, a opinião, o que ela tem de diferente",
 "gancho": "Uma frase de abertura, na voz dela",
 "urgente": false
}
```

- **titulo:** curto e claro, sem o nome do criador original. Ex.: "A IA de vídeo grátis que roda
  no seu computador".
- **por_que:** comece pelo número ("573 mil visualizações em 5 dias") e diga
  o que prendeu, tirado da transcrição: a abertura, a promessa, a prova e o pedido no fim. Se tem
  muito comentário, veja se o vídeo pedia para comentar uma palavra.
- **o_que_modelar:** o que dá para repetir sem copiar, como a ordem das partes, o tipo de gancho,
  o formato de lista ou de passo a passo e a duração.
- **angulo:** sai do nicho e do que o perfil vende, conforme a ficha. É o que faz o vídeo ser
  dela, e não uma cópia.
- **gancho:** uma frase só, que pare a rolagem, em português e no jeito de falar do nicho. Não
  traduza ao pé da letra o gancho de um vídeo de fora.

Não invente número nem fato que não está no vídeo. O que precisa ser conferido antes de gravar
(um preço, um lançamento, uma ferramenta que pode ter mudado) vai no fim do "por_que": "Conferir
antes de gravar: ...".
