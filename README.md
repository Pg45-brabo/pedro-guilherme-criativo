# Pedro Guilherme Criativo

Máquina de criativos em vídeo para Meta Ads (9:16, Instagram e Facebook), feita para gastar zero: voz grátis, clipes de banco gratuito, montagem em código.

Dois jeitos de montar:
- **Montador por receita** (`ad_montar.py`): clipes de vídeo + voz + legenda + balões de texto + cartão final. Exemplo: Saladas no Pote.
- **Motion graphics** (`motion_cartinhas.py`): cartas, leque, folha impressa e botão animados em Python. Exemplo: Cartinhas de Natal.

Comece por `docs/COMECE_AQUI.md`. O método completo (pesquisa de público, conselho, montagem, conferência) está em `docs/FABRICA_DE_CRIATIVOS.md`; como usar o conselho de copy no NotebookLM, em `docs/CONSELHO_NOTEBOOKLM.md`; os aprendizados dos testes, em `docs/APRENDIZADOS.md`. Natal e Saladas são só exemplos: a fábrica serve para qualquer tema.

## Mapa
- `scripts/ad_voz.py`: locução (Edge TTS, grátis, sem conta) com tempo real de cada frase.
- `scripts/ad_montar.py`: monta o vídeo a partir de uma receita JSON.
- `scripts/ad_clips.py`: baixa clipes do Mixkit e gera folha de contato para escolher trechos.
- `scripts/ad_limpar_legenda.py`: apaga legenda queimada de um clipe.
- `scripts/bg_natal.py` e `scripts/motion_cartinhas.py`: criativo de Natal.
- `examples/ads/`: roteiros e receitas prontas, mais um `modelo` para copiar.
- `fonts/`: Poppins e Lora (licença OFL).
- `tests/`: `python -m pytest -q tests`.

Nada gerado vai para o Git: vídeos, clipes e `.env` ficam fora (`.gitignore`).
