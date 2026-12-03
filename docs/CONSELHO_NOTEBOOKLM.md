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

## Como montar o seu notebook (passo a passo)
1. Entre em notebooklm.google.com com a sua conta Google e clique em **Criar novo notebook**. Nome sugerido: "Conselho de Criativos".
2. Clique em **Adicionar fonte**, escolha **YouTube** e cole o link de cada vídeo abaixo. Procure cada título no YouTube (canal VTurb, série "Segredos da Escala") e copie o endereço. Adicione cada vídeo uma vez só:
   - A Fórmula Dos Criativos Que Vendem 7D/Dia, Anthony Carreiro (Segredos da Escala #105)
   - De Professora A +100MM Em Vendas Como Copywriter (Em Apenas 6 Meses!), Angélica Furtado (#143)
   - Ela Já Faturou +100MM Com Suas Copys (Aos 17 Anos!), Amanda Khayat (#123)
   - Fazendo Criativos Que Vendem Milhões Na Prática, Tiago Filemon (#046)
   - O Ex-Militar Que Fatura 8D/Mês No Digital, Diogo Kobata (#059)
   - Os Segredos Dos Criativos Que Vendem 1M/Dia, Bruna C., Luisa e Bruna R. (#116)
3. Aguarde o NotebookLM terminar de processar (cada fonte mostra um visto). Confira que são 6 fontes.
4. Opcional: adicione também o link da página de oferta do seu produto como fonte, para o conselho conhecer preço, bônus e garantia reais.
5. Teste com um prompt do catálogo abaixo. Se a resposta citar os especialistas, está funcionando.

## Catálogo de prompts que funcionam bem
Troque o que estiver entre colchetes.
1. **Escrever e criticar roteiro (20 a 70 s):** "Atue como um painel formado por Anthony Carreiro, Amanda Khayat e Angélica Furtado. Avalie o roteiro a seguir para Meta Ads, dê nota de 0 a 10 para ritmo, aterrissagem e CTA, e reescreva em frases curtas sem conectores: [roteiro]."
2. **Ganchos escritos e visuais:** "Com base em Anthony Carreiro e Amanda Khayat, crie 5 ganchos escritos e 3 ideias de ganchos visuais para o nicho de [nicho], com a frase da caixa branca do topo da tela."
3. **Nome do método (nome chiclete):** "Seguindo Angélica Furtado e Amanda Khayat, crie 5 nomes chiclete para um método de [solução], explicando em uma frase como cada um tira a culpa do cliente."
4. **Nível de consciência e sofisticação:** "Analise o nível de consciência e sofisticação do público de [nicho] com base em Diogo Kobata e Amanda Khayat e diga se devo usar causa raiz, superestrutura ou prova de mecanismo."
5. **Oferta, ancoragem e garantia:** "Com base em Tiago Filemon e Anthony Carreiro, estruture o bloco de oferta em 4 etapas para um produto de R$ [valor], com o contraste de custo entre a dor diária e a economia do método."
6. **Objeções e deslocamento de culpa:** "Usando Diogo Kobata e Tiago Filemon, liste as 3 maiores objeções do público sobre [tema] e crie frases que tirem o peso moral do lead."
7. **Provas:** "Com base em Angélica Furtado e Anthony Carreiro, indique quais elementos de prova visual e tátil devo colocar no meio do anúncio sem parecer propaganda apelativa."
8. **Compliance Meta:** "Analise se este texto fere as regras do Meta Ads sobre atributos pessoais ou emagrecimento, com base em Diogo Kobata e Angélica Furtado: [texto]." Sempre confira também a política oficial da Meta.
9. **Decupagem de criativo curto:** "Com base em Bruna Campolina e Luísa Veloso, monte a decupagem cena por cena de um anúncio de 30 segundos, com ritmo de cortes, grafismos e momento do CTA."

## O que o conselho NÃO cobre
Configuração do gerenciador de anúncios (pixel, campanhas, orçamento), VSL longa completa, e-mail e WhatsApp, lançamento ao vivo, contabilidade e jurídico, programas e configurações de edição de vídeo. Para esses assuntos, use outras fontes e confira os dados.
