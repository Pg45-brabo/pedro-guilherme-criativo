# Novo criativo em 6 passos

1. **Copy**: roteiro em frases curtas, cada uma com `id` e `block` (gancho, corpo, cta...). Copie `examples/ads/modelo_fala.json` para `examples/ads/<nome>_fala.json`. Use `show` quando o texto na tela for diferente da fala (ex.: "R$ 29,90").
2. **Clipes**: `python scripts/ad_clips.py mixkit data/input/ads/<nome> <ids...>` baixa do Mixkit. Clipes de outras fontes licenciadas vão na mesma pasta à mão. `python scripts/ad_clips.py folha data/input/ads/<nome>` gera a folha de contato para escolher os trechos. Se o clipe tiver legenda queimada: `python scripts/ad_limpar_legenda.py clipe.mp4 clipe_clean.mp4 [y0 y1]`.
3. **Receita**: copie `examples/ads/modelo.json` para `examples/ads/<nome>.json`. `blocos` diz quais clipes (`f`, `s` início, `e` fim, `w` peso) cobrem cada bloco da fala. `grafismos` são os balões de texto, ligados à fala por âncoras (`"g1:end+0.3"`, `"n3:start"`). `cartao_final`, `destaques` (palavras amarelas na legenda) e `fontes_origem` também ficam aqui.
4. **Rodar**: `bash scripts/ad.sh <nome>` gera a voz (Edge TTS, grátis) e monta. Vídeos finais em `~/Downloads/Criativos Prontos` (arquivos de trabalho em `data/runs/ad_<nome>`): `criativo_<nome>.mp4` (cheio) e `..._leve.mp4` (720p, ~10 MB, é o que se envia).
5. **Conferir**: o montador avisa quando dois grafismos se sobrepõem. Olhe quadros em vários pontos, ouça a voz inteira, confira volume (alvo entre -16 e -15 LUFS), zonas livres (10% em cima e embaixo) e o cartão final. Ortografia de tudo que aparece na tela.
6. **Registrar**: origem dos clipes em `fontes_origem`; nada de promessa de resultado, antes/depois enganoso, urgência falsa ou logo de marca de terceiros.

Para motion graphics (sem clipes de vídeo como base), veja `scripts/motion_cartinhas.py`: é um exemplo completo de cenas animadas quadro a quadro (Pillow + ffmpeg), com tempos amarrados às palavras da voz.
