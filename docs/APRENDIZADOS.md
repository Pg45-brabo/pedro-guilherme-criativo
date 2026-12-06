# Aprendizados dos testes

Registro do que funcionou e do que deu errado nos dois primeiros criativos (Saladas no Pote e Cartinhas de Natal). Leia antes de criar o seu.

## Copy e oferta
- Gancho de curiosidade ganha de gancho de oferta. Ex.: "Não compre lembrancinha de Natal antes de ver o que acontece quando você abre este papel" prende mais que "Quer uma lembrancinha barata?".
- Dê nome ao método, fácil de falar em voz alta (ex.: "Cartão Dobrável de Fé", "salada no pote em camadas"). Nome difícil trava a locução ("Salada Selada" tropeçava).
- Ancoragem com conta verificável: R$ 10 por 140 cartinhas dá menos de R$ 0,08 cada. Só use número que você consegue provar.
- Inversão de risco: "só pague depois de receber" derruba a objeção principal. Só prometa se for verdade na operação.
- Urgência só se for real. "Natal está chegando" vale; "é nesta semana" não, se não for.
- Meta: sem atribuir condição pessoal ao espectador (fé, saúde, corpo), sem promessa de resultado, sem antes/depois enganoso, sem logo ou personagem de terceiros.
- Ao usar um conselho de copy (pessoa, grupo ou IA), critique a resposta: nota que a própria IA se dá não vale, e ela inventa fatos (preço de loja, "menos de 1 minuto"). Corte tudo que você não consegue provar.
- Headline do topo igual à do criativo escalado que você quer superar. Headline fraca derruba um bom roteiro.

## Voz
- Use `pt-BR-FranciscaNeural` (feminina) ou `pt-BR-AntonioNeural` (masculina). A Thalita é multilíngue e escorrega para sotaque espanhol.
- Gere frase por frase e grave o tempo real de cada uma (`fala.json`): a legenda e as animações se amarram às palavras, e trocar a voz refaz só esse passo.
- Roteiro de 20 a 25 s cabe em cerca de 5 frases. Se passar, aumente um pouco a `rate` em vez de cortar sentido.
- Voz mais natural: ElevenLabs grátis tem 10 mil caracteres por mês (uns 25 criativos de 400 caracteres de fala). Use com moderação.

## Imagem e vídeo
- Imagens que a IA desenha saem feias. Regra do projeto: procurar imagens e clipes reais em banco gratuito (Mixkit tem licença gratuita comercial) e só montar, animar e escrever em cima.
- Pexels, Pixabay e Unsplash costumam bloquear download por servidor; baixe no navegador e coloque na pasta. YouTube pede login. Nunca use cookie ou contorno.
- O clipe do produto real rende mais que mockup ou banner da página de oferta.
- Clipe curto vira câmera lenta leve (até 2x); evite quadro branco no início ou fim (ajuste `s`).
- Legenda queimada num clipe: não cubra com barra preta (fica feio e ocupa tela). Apague com `ad_limpar_legenda.py` (máscara por cor + inpaint do OpenCV, 19x19 e raio 5) e ponha legenda própria grande.

## Legenda, texto e layout
- Legenda grande, palavra por palavra: Poppins Bold 112 a 124 px em 1080x1920, contorno grosso, destaque dourado nas palavras de venda. Texto pequeno na tela do celular não se lê.
- Mantenha livres os 10% de cima e de baixo (os apps cobrem essas faixas). Título começa em y 200, legenda termina antes de y 1700.
- Grafismos sobrepostos viram bagunça: o montador avisa; termine um antes de começar o outro.
- Eventos de legenda que se sobrepõem empilham duas linhas: corte o fim de cada um no início do próximo.
- Cartas que caem pela tela não devem passar por cima do título no momento em que ele aparece. Deixe o título entrar só quando as cartas pousarem.

## Áudio e exportação
- Volume final entre -16 e -15 LUFS (`loudnorm`). Música baixa (cerca de 55%) por baixo da voz.
- Trilha sintética simples (caixa de música) evita direito autoral quando a melodia é de domínio público ("Noite Feliz"). Para trilha pronta, use Mixkit Music e registre a origem.
- Envie sempre a versão leve (720x1280, crf 27): fica entre 4 e 10 MB. O arquivo cheio só se pedirem.

## Fluxo de trabalho que economiza tempo
- Peça aprovação de 3 a 4 quadros antes de renderizar o vídeo inteiro.
- Renderize quadros soltos (`motion_cartinhas.py ... quadros t1 t2 t3`) para ajustar posições e tempos; o vídeo inteiro leva cerca de 2 minutos.
- Monte uma folha de contato dos clipes (`ad_clips.py folha`) e escolha olhando, não pelo nome do arquivo.
- Cada criativo novo: copie o `modelo`, troque roteiro e clipes, rode `ad.sh`. Não reescreva script.

## Limitações conhecidas
- A voz é sintética; locução humana faz diferença em conversão. A edição lê `voz.mp3` e `fala.json`, então dá para trocar depois.
- `bg_natal.py` recria o fundo de forma aproximada (o vídeo do exemplo usou uma versão feita à mão); há uma emenda leve perto da vela. Se incomodar, use só flocos e poeira.
- Os exemplos `saladas_v2` dependem de clipes que não estão no repositório (foram do dono do produto); use-os só como modelo de receita.

## Cartinhas de Fé (Natal, produto do Pedro)
- Cartinhas reais recortadas dos PDFs do produto (`recortar_cartinhas.py`) rendem um criativo bonito sem nenhuma imagem de IA. Animação em `motion_cartinhas_fe.py`.
- Sem acesso à voz (rede bloqueada), dá para entregar uma versão só com trilha e legenda (`... sem_voz`); a versão com voz usa os mesmos quadros.
- Conselho do NotebookLM disse que "Sobrou pra você" fere a regra de condição pessoal da Meta: não fere (a regra trata de religião, saúde, corpo). Sempre conferir.
- Quando a rede bloqueia o Edge TTS, `ad_voz.py` aceita voz offline: `"voice": "rhvoice:Leticia-F123"` (apt `rhvoice rhvoice-brazilian-portuguese`). Soa mais sintética que a Francisca; escreva a fala do jeito que se pronuncia ("cem", "uátsap") e deixe o texto da tela em `show`. Rate 12 deixou 7 frases em 24 s.

## Tradução de criativo pronto para espanhol (dez/2026)
- `scripts/legendar_es.py`: borra a faixa da legenda antiga com máscara suavizada (y 760 a 1050) e escreve a nova no mesmo estilo. Uma faixa sem borda suave fica com cara de retângulo, e uma faixa estreita deixa a última linha antiga aparecendo embaixo.
- Mantenha no máximo 2 linhas por grupo de legenda.
- A dublagem precisa usar o mesmo texto da legenda (lista G), já com os trechos de saúde suavizados.
- Na nuvem, Edge TTS e os pesos do demucs são bloqueados, então a dublagem roda no Mac.
