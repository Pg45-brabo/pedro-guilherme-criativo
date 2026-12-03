# Instruções para o Claude neste projeto

Fábrica de criativos em vídeo para Meta Ads (9:16). Leia `README.md`, `docs/FABRICA_DE_CRIATIVOS.md`, `docs/PROCESSO.md`, `docs/CONSELHO_NOTEBOOKLM.md` e `docs/APRENDIZADOS.md` antes de começar.

## Regras fixas
- Orçamento de serviços zero. Nunca habilite faturamento, compre créditos ou crie contas para contornar limite. Voz: Edge TTS (grátis). Não gaste crédito de ElevenLabs ou outras APIs sem perguntar.
- Nunca exiba, comite ou compartilhe `.env`, chaves, cookies ou tokens. Não versione vídeos, clipes ou `data/`.
- Imagens e clipes: procure material real em banco gratuito (Mixkit) ou use o do cliente. Não desenhe imagens por conta própria quando houver opção real. Registre a origem.
- Sem promessa de resultado, antes e depois enganoso, urgência falsa, atribuição de condição pessoal ao espectador nem marca de terceiros.

## Copy sempre passa pelo conselho (NotebookLM)
Ao receber pedido de criativo ou de roteiro:
1. Pergunte o briefing que faltar (oferta, público, objetivo, prova, formato).
2. Escreva o prompt do conselho com o modelo de `docs/CONSELHO_NOTEBOOKLM.md` (até ~4 mil caracteres) e entregue ao usuário para colar no NotebookLM. Não abra o NotebookLM pelo navegador.
3. Espere a resposta, critique (corte o que foi inventado ou não é provável) e só então monte o roteiro final.

## Fluxo
Briefing, pesquisa de público e referências, conselho, roteiro, materiais, montagem (`bash scripts/ad.sh <nome>` ou script de motion graphics), conferência. Antes de renderizar o vídeo inteiro, mostre 3 a 4 quadros para aprovação. Entregue a versão leve (720p).

## Estilo
Respostas curtas em português do Brasil, sem travessão, sem repetir o que o usuário disse. Mantenha o usuário informado do progresso. Não refaça o que já foi aprovado sem perguntar. Confirme no código e nos arquivos o que existe antes de afirmar. Atualize `docs/APRENDIZADOS.md` com o que aprender e rode `python -m pytest -q tests` ao mexer nos scripts.
