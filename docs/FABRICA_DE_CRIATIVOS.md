# Fábrica de criativos: o método (vale para qualquer tema)

O Natal e a salada são só exemplos. A fábrica serve para qualquer produto ou nicho. Cada criativo passa pelas mesmas 7 etapas.

## 1. Briefing
Antes de escrever uma palavra, responda:
- **Oferta**: o que é, preço, entrega, garantia, bônus.
- **Público**: quem compra, o que sente, que palavras usa, o que já tentou.
- **Objetivo**: venda direta, lead ou conversa no WhatsApp.
- **Prova**: o que você consegue demonstrar de verdade (número, imagem, demonstração).
- **Formato**: duração (20 a 25 s para teste, até 60 s), 9:16, destino do anúncio.
Se faltar algo, diga a suposição no topo do roteiro e siga.

## 2. Pesquisa de público e referências
- Biblioteca de Anúncios da Meta: procure por palavra do nicho e ordene por impressões; anúncio que roda há semanas é anúncio que paga a conta. Anote gancho, promessa, mecanismo e oferta de 5 a 10 anúncios.
- Comentários de anúncios e de perfis grandes: copie as palavras exatas do público (dores, objeções, desejos).
- Desmonte o criativo de referência em função de cada trecho (gancho, ponte, corpo, CTA) e escreva a estrutura sem as palavras originais. Modelar é pegar a estrutura, nunca a cópia.
- Nível de consciência do público decide o gancho: quem já conhece o produto responde a preço e prova; quem só sente o problema responde a curiosidade e identificação.

## 3. Conselho (NotebookLM) para escrever a copy
A copy passa por um "conselho" de copywriters montado no NotebookLM. O fluxo está em `docs/CONSELHO_NOTEBOOKLM.md`: você cola o prompt lá, volta com a resposta e critica antes de usar. Nunca peça a copy final direto sem passar por ele.

## 4. Roteiro
Frases curtas, cada uma com `id` e `block` (`examples/ads/modelo_fala.json`). Uma ideia por criativo. Gancho de curiosidade nos primeiros 3 segundos, prova antes da explicação, CTA único e claro. Revise ortografia.

## 5. Materiais
Clipes e fotos reais de banco gratuito (Mixkit) ou do próprio cliente, nunca imagem inventada por IA quando houver alternativa real. Folha de contato para escolher os trechos (`ad_clips.py folha`). Registre a origem de cada arquivo.

## 6. Montagem automática
- Voz: `ad_voz.py` (Edge TTS, grátis) gera frase por frase e grava o tempo real.
- Vídeo por receita JSON: `ad_montar.py` junta clipes, legenda palavra por palavra, balões de texto e cartão final, tudo amarrado à fala.
- Motion graphics: `motion_cartinhas.py` mostra como animar cartas, leque, folha e botão quadro a quadro com Pillow e ffmpeg, ancorando cada cena nas palavras da voz. Copie e troque os textos, imagens e tempos para outro tema.
- Cada criativo novo: copie o `modelo`, troque roteiro e clipes, rode `bash scripts/ad.sh <nome>`.

## 7. Conferência e entrega
Quadros em vários pontos, voz inteira, volume (-16 a -15 LUFS), zonas livres de 10%, ortografia, avisos de sobreposição, versão leve (720p) para enviar. Antes de renderizar o vídeo todo, mostre 3 a 4 quadros para aprovação. Registre os aprendizados em `docs/APRENDIZADOS.md`.
