# Bridge Resolve
### a Jubart solution

Janela flutuante que lê os logos e cores das suas Creative Cloud
Libraries (sincronizadas localmente pelo Creative Cloud desktop, sem
download manual) e importa direto para o Media Pool do DaVinci Resolve
com um clique. Tema visual oceânico ("Bridge Resolve" / bioluminescente)
aplicado via QSS — ver FATHOM_DESIGN.md para o sistema completo.

## Build de distribuição (executável único e protegido)

O `build.bat` agora encadeia dois passos:
1. **PyArmor** ofusca todo o código (bytecode criptografado, ilegível
   em descompiladores comuns).
2. **PyInstaller** empacota o código já ofuscado num único
   `BridgeResolve.exe` que roda sem Python instalado.

Rode `build.bat` numa máquina Windows com Python, e distribua apenas o
`release\BridgeResolve.exe`. Alternativa sem Windows local: o workflow
do GitHub Actions (`.github/workflows/build-windows.yml`) faz o mesmo
na nuvem.

### Notas honestas sobre a proteção
- PyInstaller **sozinho não protege nada** — o bytecode é extraível em
  minutos com ferramentas gratuitas. É por isso que o PyArmor vem antes
  no pipeline; nunca pule essa etapa num build de distribuição.
- Nenhuma proteção de software é 100% inquebrável. O PyArmor eleva o
  custo de engenharia reversa de "trivial" para "esforço especializado
  significativo", que é o padrão realista de proteção comercial.
- O build de teste aqui usou a versão **trial** do PyArmor, que tem
  limites (marca o binário como trial e restringe alguns recursos).
  Para distribuição comercial em larga escala, adquira uma licença do
  PyArmor (pyarmor.readthedocs.io) — a linha de comando do build não
  muda, só o registro da licença antes (`pyarmor reg <arquivo>`).
- Para distribuição em larga escala no Windows, considere também
  **assinatura de código** (certificado code-signing): sem ela, o
  SmartScreen do Windows mostra aviso de "editor desconhecido" para
  cada usuário novo. É um custo anual (~US$100-400) e um processo de
  verificação de identidade, independente do PyArmor.


## Divisão por CLIENTE (resolvido de vez)

Depois de analisar o `manifest` de verdade (é JSON, apesar de não ter
extensão no nome do arquivo - isso não era óbvio antes), descobrimos a
peça que faltava: cada asset tem um campo `library#groups` que aponta
pro grupo/pasta dentro da biblioteca, e esse grupo é EXATAMENTE a
organização por cliente que você já usa no painel Libraries da Adobe
(confirmado com nomes reais: "STELLA", "TRUSTH", "MARCELA GALVÃO" etc).

Isso elimina a necessidade de renomear tudo manualmente:
- **Nome do asset**: vem direto do manifest (`"name"`, ex: "BRANCO",
  "Arte 2") - já é o nome real que você ou o cliente deu.
- **Tipo do asset**: também vem do manifest (`type`) - cor
  (`element.color+dcx`) ou logo (`element.image+dcx`). Fontes e outros
  tipos são ignorados, fora do escopo do app.
- **Cor**: o valor RGB já vem embutido no manifest
  (`color#data.value`), sem precisar de nenhum arquivo de imagem.
- **Logo**: a pré-visualização vem de `cache.json` (dentro de
  `renditions/<biblioteca>/`), que mapeia o ID do asset pro PNG certo.
- **Cliente**: resolvido a partir do `library#groups` do asset, cruzado
  com o nome do grupo em outro nó do mesmo manifest.

A árvore de navegação agora tem 2 níveis: **biblioteca** (🔒 privada /
🤝 compartilhada) e, dentro dela, **cliente**. Como a maioria dos
editores usa uma única biblioteca compartilhada com tudo dentro, é o
nível de cliente que resolve a divisão de verdade.

O renomear manual (clique direito no asset, ou "Renomear em lote" com
um cliente selecionado) continua disponível para os casos em que o
nome/tipo automático não veio como esperado, mas deixa de ser
obrigatório.

## Como funciona




1. O Creative Cloud desktop já sincroniza suas Libraries automaticamente
   em uma pasta local. O app lê essa pasta (sem falar com a nuvem da
   Adobe diretamente — a API oficial para isso está fechada para novas
   integrações).
2. Um clique num logo ou cor chama a API de scripting do DaVinci Resolve
   e importa o asset direto no Media Pool.

## Pré-requisitos

- **DaVinci Resolve Studio** (a versão gratuita tem a API de scripting
  limitada e pode não suportar todas as chamadas usadas aqui).
- Python 3.10+
- Habilitar o scripting externo no Resolve:
  `Preferences > System > General > External scripting using` → `Local`
- Ter ao menos uma Creative Cloud Library sincronizada (aberta uma vez
  em qualquer app Adobe com o painel Libraries).

## Gerando um .exe (para o time usar sem instalar Python)

Isso precisa ser feito **uma vez**, por uma pessoa (ex: você), em uma
máquina Windows. Depois disso, o `.exe` gerado pode ser copiado e
distribuído para qualquer editor do time — eles não precisam instalar
Python nem nada.

### Opção A — Build local (mais simples, requer Windows + Python instalado uma vez)

1. Instale Python 3.10+ em uma máquina Windows: https://www.python.org/downloads/
   (marque "Add Python to PATH" durante a instalação).
2. Dê dois cliques em `build.bat`.
3. O executável final fica em `dist\ResolveAssetBridge.exe`.
4. Distribua esse arquivo `.exe` para o time — só ele, mais nada.

### Opção B — Build na nuvem via GitHub Actions (não precisa nem de Windows local)

1. Suba esta pasta para um repositório no GitHub (pode ser privado).
2. Vá na aba **Actions** do repositório e rode o workflow
   **"Build Windows EXE"** (botão "Run workflow"), ou apenas dê um
   `git push` na branch `main`.
3. Quando a execução terminar (alguns minutos), baixe o `.exe` gerado
   em Actions → execução mais recente → seção **Artifacts**.

Isso usa uma máquina Windows temporária do próprio GitHub para compilar
— você não precisa ter Windows nem Python na sua máquina.

## Setup (para rodar via código, sem gerar .exe)

```bash
pip install -r requirements.txt
```

## Passo 1 — Calibrar o parser (IMPORTANTE, fazer antes de usar)

A estrutura interna das CC Libraries não é documentada oficialmente.
O parser (`cc_parser.py`) foi escrito com base em relatos da
comunidade Adobe sobre a estrutura de pastas (`LIBS/<id>/creative_cloud/
{dcx,Renditions}`), mas o formato exato dos manifestos JSON de cor pode
variar. Rode primeiro:

```bash
python inspector.py
```

Isso imprime a árvore de pastas real da sua máquina e uma amostra dos
arquivos `.json` encontrados. Cole essa saída de volta na conversa para
ajustarmos `_extract_color_from_json()` em `cc_parser.py` com o formato
exato que a Adobe está usando no seu caso — principalmente o
reconhecimento de cores, que é a parte mais heurística do parser hoje.
Reconhecimento de logos (via pasta `Renditions`) tende a ser mais
confiável, pois já existem PNGs prontos ali.

## Passo 2 — Rodar o app

```bash
python main.py
```

- Abra o DaVinci Resolve com um projeto e um bin selecionado antes de
  clicar em um asset — o import cai na pasta (bin) atualmente ativa.
- O status no topo da janela mostra se está conectado ao Resolve.
- A lista de assets atualiza sozinha a cada 15s (ajustável em
  `config.py`, `AUTO_REFRESH_INTERVAL_MS`) e também via botão
  "Atualizar".

## Limitações conhecidas / próximos passos

- **Cores**: como o Resolve não expõe (de forma documentada) um jeito
  de criar um gerador "Solid Color" nativo via scripting, o app gera um
  still PNG 1920x1080 com a cor exata e importa esse arquivo. Funciona,
  mas não é um gerador nativo editável como você teria criando manualmente
  no Resolve.
- **Parser de cor**: heurístico, precisa validação (ver Passo 1).
- **Mac**: os caminhos de pasta assumidos (`LIBS/.../dcx`,
  `.../Renditions`) foram confirmados para Windows pela comunidade; no
  Mac a estrutura interna pode ter nomes diferentes — o `inspector.py`
  também serve para validar isso.
- Sem suporte a inserir direto na timeline (fora do escopo combinado —
  só Media Pool).

## Estrutura do projeto

```
resolve_asset_bridge/
├── config.py             # caminhos das CC Libraries por SO
├── inspector.py           # ferramenta de diagnóstico (rodar primeiro)
├── cc_parser.py            # lê e interpreta a CC Library local
├── aliases.py               # apelidos de biblioteca e de asset
├── worker.py                  # roda tarefas pesadas em background thread
├── resolve_bridge.py          # fala com o Resolve via API de scripting
├── ui.py                       # janela flutuante (PySide6)
├── main.py                      # ponto de entrada
├── build.bat                    # gera o .exe (Windows)
├── resolve_asset_bridge.spec     # config do PyInstaller
└── requirements.txt
```
