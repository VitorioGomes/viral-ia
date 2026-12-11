# Quando algo dá errado

| O que aparece | O que fazer |
|---|---|
| `python` não é reconhecido | Instale o Python (veja o passo 1 do roteiro) e abra o terminal de novo. No Mac, tente `python3` |
| `No module named faster_whisper` ou `yt_dlp` | `python -m pip install -r sistema/requisitos.txt` |
| "Ainda não existe a ficha" | Monte a ficha ([ficha.md](ficha.md)) |
| "Nenhum serviço com crédito" | Falta a chave, ou o crédito acabou. Veja [servicos.md](servicos.md) |
| "recusou a chave" / "recusou o token" | A chave foi copiada pela metade ou foi trocada no site. Peça de novo e rode o `chave.py` |
| Um criador sem Reels ou com erro no ranking | O @ está errado, o perfil é privado ou foi trocado. Confirme com a pessoa e corrija a ficha |
| Uma palavra do TikTok com 0 vídeos | Palavra rara demais. Troque por uma mais comum |
| Poucos destaques no TikTok | Baixe o `minimo_views` da ficha (nicho pequeno) |
| "não deu para baixar" na transcrição | O vídeo saiu do ar, é um carrossel ou o link expirou. Rode a busca de novo (no mesmo dia não gasta) e transcreva logo depois |
| Transcrição lenta | Sem placa de vídeo, cada vídeo leva uns 20 segundos. Transcreva só os candidatos de verdade |
| Na primeira transcrição, demora para começar | O modelo de transcrição é baixado uma vez, uns 500 MB sem placa de vídeo e mais com ela |
| A tela não abre | Rode `python sistema/tela.py` de novo. Se a porta estiver ocupada, ele abre a que já está ligada. O endereço é http://localhost:4777 |
| Cartão sem capa na tela | A imagem não veio na busca. O link "Ver o original" continua funcionando |
