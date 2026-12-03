# Comece aqui (5 passos, tudo grátis)

## Mac (leia primeiro se você usa Mac)
1. Abra o app **Terminal**. Instale as ferramentas básicas: `xcode-select --install` (dá o `git`).
2. Instale o Homebrew em brew.sh (um comando que o site mostra). Depois: `brew install python ffmpeg`. O ffmpeg do Homebrew já vem com o necessário para a legenda.
3. No Mac o comando é `python3` e `pip3`, não `python` e `pip`. Onde este guia disser `python`, use `python3`. Dentro do ambiente virtual (`source .venv/bin/activate`) `python` e `pip` também funcionam.
4. **Não precisa conectar o GitHub para baixar**: o repositório é público. Rode no Terminal, na pasta onde quer o projeto: `git clone https://github.com/rafaelmatospradoprado-hue/pedro-guilherme-criativo`. Se o git der problema, no navegador abra o repositório, clique em **Code** e **Download ZIP**, e descompacte. Funciona igual.
5. Entre na pasta: `cd pedro-guilherme-criativo` e abra o Claude Code ali (`claude`).
6. Para **enviar** alterações ao GitHub dele (opcional, só depois): crie sua conta, faça o **Fork** do repositório, clone o seu fork e rode `gh auth login` (instale com `brew install gh`) para entrar com o navegador, sem digitar senha no Terminal.
7. A pasta onde o projeto fica pode ser qualquer uma (por exemplo `~/Projetos`). Os vídeos finais saem em `~/Downloads/Criativos Prontos`; os arquivos de trabalho ficam em `data/runs`.

## 1. Instalar
- Python 3.10 ou mais novo e `ffmpeg` (com `ffprobe`) no PATH. Teste: `ffmpeg -version`.
- Dentro da pasta do projeto:
  `python -m venv .venv`, ativar (`source .venv/bin/activate` no Mac/Linux, `.venv\Scripts\activate` no Windows) e `pip install -r requirements.txt`.
- Conferir: `python -m pytest -q tests` deve passar 5 testes.

## 2. Contas
- **Nenhuma é obrigatória.** A voz usa o Edge TTS (sem conta e sem chave) e os clipes vêm do Mixkit (sem conta).
- Opcional: **Google AI Studio** (grátis) para ajudar a escrever roteiro e pensar copy; **ElevenLabs** (grátis, 10 mil caracteres por mês) só se quiser uma voz mais natural. Cada pessoa cria a sua chave. Nunca mande chave para outra pessoa nem suba o `.env` no GitHub.
- Se quiser usar chaves: `cp .env.example .env` e preencha.

## 3. Primeiro criativo de teste (Natal)
```
python scripts/ad_clips.py mixkit data/input/ads/cartinhas 24651 15927 13980 13207 17161 18828 32935
python scripts/ad_voz.py examples/ads/cartinhas_fala.json data/runs/ad_cartinhas/voz
python scripts/bg_natal.py data/input/ads/cartinhas data/runs/ad_cartinhas/bg.mp4 24
python scripts/motion_cartinhas.py data/input/ads/cartinhas data/runs/ad_cartinhas
```
Vídeos finais em `~/Downloads/Criativos Prontos`: `criativo_cartinhas.mp4` (cheio) e `criativo_cartinhas_leve.mp4` (720p, o que se envia).
Para ver só alguns quadros antes de renderizar: `... data/runs/ad_cartinhas quadros 2 6.5 12 20`.

## 4. Seu próprio criativo
Siga `docs/PROCESSO.md` (6 passos). Resumo: roteiro curto em frases, clipes, receita JSON, `bash scripts/ad.sh <nome>`, conferir quadros e áudio, registrar a origem dos clipes.

## 5. Trabalhar com Git
`main` fica estável. Cada pessoa trabalha na própria branch (`git checkout -b pedro/meu-criativo`) e abre Pull Request. Não versione vídeos, `data/` nem `.env`.

## Problemas comuns
- Voz não gera: precisa de internet (o Edge TTS é online). Em redes com proxy defina `HTTPS_PROXY`.
- Legenda sem fonte: confira se a pasta `fonts/` está no projeto.
- Mixkit falhou para um id: aquele clipe saiu do ar; escolha outro no site e use o id da URL.

## Se a voz não gerar (rede bloqueada)
O Claude precisa rodar **no seu computador**, não numa máquina da nuvem: a máquina da nuvem bloqueia Edge TTS e ElevenLabs. Use o Claude Code no Terminal (`claude`, dentro da pasta do projeto) ou o app Claude para desktop com a pasta adicionada. Alternativas, nesta ordem:
1. Rodar localmente no Mac: o Edge TTS funciona e, se falhar, a voz do macOS (Luciana, grátis) entra sozinha. Para forçar: `VOZ=mac bash scripts/ad.sh <nome>`.
2. Gerar a voz em qualquer site (ElevenLabs, por exemplo) e salvar cada frase como `data/runs/ad_<nome>/voz/<id>.mp3` (os `id` estão no `_fala.json`). O script aproveita os arquivos existentes e só monta.

## Chaves (importante)
Nunca cole chave de API em chat. Se colou, apague essa chave no site do serviço (ElevenLabs: Settings, API Keys) e crie outra. Chave nova vai só no arquivo `.env` da sua pasta, que nunca vai para o GitHub.
