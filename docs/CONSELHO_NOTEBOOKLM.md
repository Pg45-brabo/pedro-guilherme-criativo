# Conselho de copy no NotebookLM

O conselho é um notebook no NotebookLM com os materiais de copy (livros, aulas, transcrições) carregados. Ele ajuda a escrever e melhorar a copy. Regras do projeto:

1. **O Claude não abre o NotebookLM.** Ele escreve o prompt, você cola lá e traz a resposta de volta. Isso economiza créditos e evita erro de automação.
2. **Prompt curto**: até cerca de 4 mil caracteres (o NotebookLM tem limite).
3. **Sempre passe pelo conselho** antes de fechar roteiro de um criativo novo.
4. **Critique a resposta.** O conselho se dá nota alta, mas inventa fatos (preço de loja, prazos, "menos de 1 minuto"). Corte tudo que você não consegue provar, e não deixe urgência falsa passar.
5. A decisão final é sua. Quando o conselho e a regra de compliance conflitam, vale a regra.

## Modelo de prompt (copie e preencha)

```
Atue como um conselho de copywriters de resposta direta. Use só o que está nos materiais carregados; se algo não estiver neles, diga "não está nos materiais" em vez de inventar.

CONTEXTO
Oferta: [o que é, preço, entrega, garantia]
Público: [quem, dor, desejo, palavras que usa]
Objetivo: [venda direta / lead / WhatsApp]
Prova disponível: [o que dá para demonstrar]
Formato: vídeo vertical [duração] s, voz [feminina/masculina] calma, para [Instagram/Meta]
Roteiro atual:
[cole o roteiro em frases numeradas]

PEÇO
1. Nota de 0 a 10 do roteiro atual e os 3 maiores problemas, com a regra da copy que cada um quebra.
2. Três ganchos diferentes (curiosidade, identificação, prova), de até 8 palavras, cada um com a hipótese que testa.
3. Um nome fácil de falar em voz alta para o método ou produto.
4. Uma ancoragem de preço usando só números verificáveis.
5. O roteiro reescrito em [N] frases curtas, com gancho nos 3 primeiros segundos, prova antes da explicação e um CTA único.

REGRAS
Sem promessa de resultado garantido, sem atribuir condição pessoal ao espectador, sem antes e depois enganoso, sem urgência falsa. Português do Brasil falado, frases curtas. Marque com [?] qualquer afirmação que dependa de dado que eu não forneci.
```

## Depois da resposta
- Compare com o roteiro original e fique com o que melhora, não com tudo.
- Marque o que o conselho inventou e remova.
- Se algo ficou fraco, mande uma segunda rodada curta só sobre esse ponto.
