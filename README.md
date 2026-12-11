# Viral IA

Acha o que está viralizando no seu nicho, aqui e lá fora, e entrega assuntos prontos para virar
vídeo. Roda no seu computador, com a ajuda da sua IA.

## O que ele faz

- **Lê os criadores que você acompanha** e mostra os Reels que passaram muito da média de cada um.
  Um vídeo com 10 vezes a média do criador quer dizer que o assunto puxou, e não o tamanho do
  perfil.
- **Busca no TikTok as palavras do seu nicho**, no Brasil e lá fora. Mostra os vídeos que foram
  muito além do tamanho do perfil, como os de perfis pequenos com centenas de milhares de
  visualizações.
- **Assiste aos vídeos por você.** Transcreve os mais fortes no seu computador, sem custo.
- **Entrega o assunto pronto:** por que o vídeo deu certo, o que modelar, o ângulo para o seu
  perfil e uma sugestão de gancho.
- **Tela no navegador** com os assuntos em cartões. Você escolhe, descarta e marca o que já
  gravou, e o mesmo assunto não volta a aparecer.
- **Radar:** uma busca rápida, para os outros dias da semana, que pega o que está subindo agora.

## Como instalar

Você precisa do Claude Code (no app do Claude ou no VS Code), do Codex ou do Gemini CLI, e do
[Git](https://git-scm.com). O Python a IA verifica e instala com você.

Abra uma pasta vazia na sua IA e cole:

```
Clone o repositório https://github.com/VitorioGomes/viral-ia e siga o roteiro em skill/VIRAL.md.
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

- **Serviço de busca:** a leitura do Instagram e do TikTok é feita pelo **ScrapeCreators** ou pelo
  **Apify**, e você pode usar os dois.
  - No ScrapeCreators, a conta nova vem com 100 créditos grátis, e dá para pegar até 1.200 a mais
    no painel. Uma busca semanal gasta uns 38 créditos.
  - O Apify dá crédito grátis todo mês.

  Quando o crédito de um acaba, a busca passa sozinha para o outro. As duas contas são criadas sem
  cartão.
- **Transcrição:** roda no seu computador. Na primeira vez, o modelo é baixado (uns 500 MB). Com
  placa de vídeo NVIDIA ela é mais rápida. Sem a placa, cada vídeo leva uns 20 segundos.
- **Os seus dados não saem do seu computador:** a ficha do perfil, os assuntos e as transcrições
  ficam em `dados/`.

## Licença

MIT. Veja [LICENSE](LICENSE).
