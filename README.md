# Viral IA

Acha o que está viralizando no seu nicho, aqui e lá fora, e entrega assuntos prontos para virar
vídeo. Roda no seu computador, com a ajuda da sua IA.

## O que ele faz

- **Mostra o que estourou no Instagram sobre o seu assunto,** de qualquer perfil, daqui e lá de fora.
- **Acompanha os criadores do seu nicho** e separa os Reels que passaram muito da média de cada um.
- **Completa com o TikTok** e com os assuntos que funcionam o ano todo.
- **Assiste aos vídeos por você.** Transcreve os mais fortes no seu computador, sem custo.
- **Entrega o assunto pronto:** por que o vídeo deu certo, o que modelar, o ângulo para o seu perfil
  e uma sugestão de gancho.
- **Escreve o roteiro** do assunto que você escolher, pronto para gravar. As suas correções viram
  regra, e o próximo já sai mais do seu jeito.
- **Tela no navegador** com os assuntos em cartões. Você escolhe, descarta e marca o que já usou, e o
  mesmo vídeo não volta.

No dia a dia, basta dizer "busca assuntos". A IA decide se é hora de uma busca completa ou de uma
rápida.

## Como instalar

Você precisa do Claude Code (no app do Claude ou no VS Code), do Codex ou do Gemini CLI, e do
[Git](https://git-scm.com). O Python a IA verifica e instala com você.

Abra a IA na pasta onde você quer usar (uma pasta vazia, a das suas notas ou a do seu editor de
vídeo) e cole:

```
Clone o repositório https://github.com/VitorioGomes/viral-ia na pasta viral-ia e siga o roteiro em viral-ia/skill/VIRAL.md.
```

A IA vai fazer isto com você:

1. instalar o que falta;
2. conectar o serviço de busca;
3. perguntar sobre o seu perfil;
4. descobrir os criadores do seu nicho;
5. fazer a primeira busca.

Para atualizar, peça à IA: "atualize o Viral IA" (ela roda `git pull`). Os seus dados ficam na
pasta `dados/` e não são apagados pela atualização.

## O que saber antes

- **Serviço de busca:** a leitura do Instagram e do TikTok é feita pelo **ScrapeCreators**, com o
  **Apify** de reserva.
  - No ScrapeCreators, a conta nova vem com 100 créditos grátis, e dá para pegar até 1.200 a mais
    no painel. Uma busca completa gasta uns 55 créditos.
  - O Apify dá crédito grátis todo mês, para umas 3 buscas completas.

  Quando o crédito de um acaba, a busca passa sozinha para o outro. As duas contas são criadas sem
  cartão.
- **Transcrição:** roda no seu computador. Na primeira vez, o modelo é baixado (uns 500 MB). Com
  placa de vídeo NVIDIA ela é mais rápida. Sem a placa, cada vídeo leva uns 20 segundos.
- **Os seus dados não saem do seu computador:** a ficha do perfil, os assuntos e as transcrições
  ficam em `dados/`.

## Licença

MIT. Veja [LICENSE](LICENSE).
