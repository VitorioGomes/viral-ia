# A ficha do perfil

A ficha fica em `dados/ficha.json` e diz o que a busca procura. Ela é montada uma vez e pode ser
mudada quando a pessoa quiser.

```json
{
 "perfil": "arroba do perfil, sem o @",
 "nicho": "do que o perfil fala, numa frase",
 "publico": "para quem ele fala",
 "vende": "o que o perfil vende, se vende alguma coisa",
 "aparece": "sim, não ou às vezes: se a pessoa aparece nos vídeos",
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

**1. Sete perguntas.** Mande todas numa mensagem só, cada uma pedindo uma coisa. Pule o que ela já
disse:

1. Qual é o @ do seu perfil?
2. Sobre o que você fala nele?
3. Quem você quer alcançar?
4. O que você vende? (Se não vende nada, tudo bem.)
5. Você aparece nos vídeos?
6. Quantos vídeos você posta por semana?
7. Quais criadores do seu nicho você já acompanha no Instagram?

**2. Palavras.** São o que traz os vídeos, então valem o cuidado. Pense em umas 12, metade em
português e metade em inglês, do jeito que alguém digitaria, e **teste antes de gravar**:

```
python sistema/buscar.py palavras "receita fit, marmita fit, dinner ideas"
```

- **"Boa":** o Instagram tem uma página de populares dela. Prefira essas, e entre elas as que têm
  vídeo recente.
- **"Fraca":** não tem a página. Ainda funciona, só com os vídeos recentes. Troque por uma parecida
  ou por uma das que o Instagram sugere na própria saída.

Se quase nenhuma em português tem vídeo recente, tudo bem: a busca lê mais páginas dos recentes para
essas. Escolha então as que melhor descrevem o que a pessoa faz **e vende** ("vender bolo de pote", e
não só "bolo").

Fique com 4 em português e 4 em inglês, específicas do nicho: palavra genérica demais traz vídeo de
tudo. Mostre as escolhidas à pessoa e grave a ficha com elas e com os criadores que ela deu.

**3. Criadores de referência.** Rode `python sistema/buscar.py descobrir`. Ele lista quem mais
apareceu entre os populares do nicho nos últimos 4 meses, e quem já está na ficha. Julgue pelo texto
se o criador é do nicho, e não pelo nome do perfil. Proponha de 8 a 15 com vídeos fortes, alguns
daqui e alguns de fora.

Corte quem não é do nicho, perfil de loja, de marca ou de notícia genérica, e quem aparece por
acaso numa palavra ambígua. A pessoa aprova a lista, e você grava editando o `dados/ficha.json`.

Depois da primeira busca, confira a ficha. Um criador que só trouxe vídeo fora do nicho
(outra língua, outro assunto) sai da ficha, e você avisa a pessoa em uma linha.

**`minimo_views`:** é o mínimo de visualizações para um vídeo entrar no ranking. O padrão
é 10 mil. Em nicho pequeno, em que quase nada passa disso, baixe para 3 mil. Em nicho grande,
suba para 30 mil.

## Mudar depois

Edite o `dados/ficha.json` com o que a pessoa pedir e mostre em uma linha o que mudou. A próxima
busca já usa a ficha nova.

**Na revisão de cada mês,** rode o `descobrir` de novo e sugira trocas: entra quem apareceu várias
vezes e ainda não está na ficha, sai quem passou semanas sem trazer nada. A pessoa aprova.
