# Terraria Editor 3DS

**By DarknessMetal7**

> **Som da logo (2026-12-29):** a logo Team Darkness Metal entra com fade-in suave, zoom sutil centrado sem cortar, leve pulso de brilho e fade-out; junto dela toca o riff de guitarra metal oficial aprovado pelo Guigo, embutido em 22050 Hz e volume seguro; pular a logo corta o som, a BGM só começa depois e falha de áudio nunca impede o app de abrir. No teste em aparelho, confira efeito e som na logo, corte ao pular/HOME e BGM sem sobreposição.

Homebrew para Nintendo 3DS, em pt-BR, para adicionar itens ao
personagem do **Terraria 3DS** — com ícone de cada item e quantidade
até o máximo que o jogo permite num slot.

> **Estado honesto (v0.3.2): visual novo em grade, escrita BLOQUEADA.**
> A v0.3.2 só adiciona a abertura com o logo da desenvolvedora
> **Team Darkness Metal** (tela de cima cheia por ~2,4 s, qualquer
> botão/toque pula) antes da grade; nada mais muda — a escrita
> continua bloqueada do mesmo jeito. Para testar esta versão,
> **desinstale o `.cia` antigo e instale o novo** (nunca por cima).
> A v0.3 refez a interface no modelo da grade de Pokémon do PKSM:
> grade de toque com os ícones dos itens na tela de baixo e o item
> selecionado grande na tela de cima, tema preto+roxo. Após o
> primeiro teste em 3DS real, os ícones foram redesenhados para
> serem reconhecíveis pelo desenho (silhueta e cores fiéis a cada
> item, desenho nosso — não são sprites oficiais), a tela de baixo
> ganhou **botões de categoria tocáveis** e um **botão lupa** que
> abre o teclado do sistema do 3DS para buscar pelo nome. A
> v0.3.1 só poliu o uso: **B** limpa a busca (ou volta para
> Todos), barrinha ciano de progresso da rolagem na grade,
> cima/baixo sem trocar de coluna na última linha incompleta e
> segurar o toque nos botões −/+ repete. Dá para
> navegar, trocar de categoria, buscar por nome, ajustar a quantidade
> e abrir a tela de confirmação — mas **nenhum arquivo do jogo é lido
> ou escrito**. O formato do save do Terraria 3DS ainda não foi
> confirmado, e escrever sem o formato confirmado arriscaria corromper
> o personagem. Confirmar um item mostra o motivo do bloqueio, sem
> alterar nada.

Repositório: https://github.com/DarknessMetal7/Terraria-Editor-3DS

## Controles

### Grade de itens (tela de baixo, estilo PKSM)
| Botão | Ação |
|---|---|
| D-pad / Circle Pad | Mover na grade 6×4 (segurar repete) |
| L / R | Trocar de categoria |
| A | Abrir a tela de confirmação do item |
| Y | Buscar por nome (teclado do sistema do 3DS) |
| B | Limpar a busca ativa; sem busca, voltar para Todos |
| SELECT | Diagnóstico do save (somente leitura) |
| Toque num item | Seleciona; tocar de novo no mesmo item abre a confirmação |
| Toque num botão de categoria | Filtra a grade (Todos, Armas, Vestimentas, Magias e Poções, Ferramentas, Blocos, Materiais, Diversos) |
| Toque na lupa "Buscar" | Abre o teclado do sistema do 3DS para buscar pelo nome |
| START | Sair |

O item selecionado aparece grande na tela de cima, com nome,
categoria, quantidade e máximo por slot. Item que não existe na
versão 3DS aparece igual aos demais, só com **contorno vermelho no
quadro** — e nunca pode ser adicionado.

**Som:** na tela principal toca a BGM criada por nós em loop
(`romfs/bgm.wav`, 22050 Hz mono, ~13,7 s, via NDSP — pausa nas
outras telas e no teclado de busca, retoma do mesmo ponto). O
`.cia` instalado também tem som de banner no HOME Menu
(`banner.wav` na raiz, ~2,8 s, embutido pelo bannertool no build;
pelo `.3dsx` o banner não toca).

### Tela de confirmação
| Botão | Ação |
|---|---|
| D-pad Esq/Dir | Quantidade −1 / +1 (segurar repete) |
| D-pad Baixo/Cima | Quantidade −10 / +10 |
| Y | Quantidade = **máximo que o jogo permite num slot** |
| X | Voltar a quantidade para 1 |
| A | Confirmar (hoje: mostra o bloqueio, não escreve) |
| B | Voltar para a lista |
| Toque | Botões −, +, MAX, Voltar e CONFIRMAR na tela de baixo (segurar −/+ repete) |

A quantidade escolhida fica lembrada por item enquanto o app estiver
aberto, e nunca passa do máximo do slot.

## Itens e sprites

- **420 itens** na base atual (`source/itens_gerados.h`, gerada por
  `tools/gerar_itens.py` a partir de `data/itens.csv`): ferramentas,
  armas, blocos, poções, materiais, equipamentos e diversos da era
  do Terraria 3DS (equivalente ao PC 1.2.x). Os **2 itens que não
  existem no 3DS** (Zenith e Snowfall Block) aparecem igual aos
  demais, só com **contorno vermelho no quadro**, sem texto marcando,
  e **nunca** são injetáveis — regra geral do projeto.
- **Máximo por slot** real do jogo por item (999, 99, 30, 1 etc.,
  conforme a base de dados); a quantidade nunca passa dele.
- **Ícones desenhados por nós, fiéis a cada item**: silhueta, cores
  características e detalhes marcantes o mais próximos possível do
  item real, para reconhecer pelo desenho na grade (espada parece
  espada, poção é frasco com o líquido na cor dela, calça parece
  calça). Não são sprites oficiais do Terraria nem extraídos de
  outro homebrew — ver `docs/itens-e-sprites.md`.
- **Sprites embutidos no app** (`romfs:/sprites/NNNN.png`, caminho
  de cada item na base gerada), sem download extra e sem arquivo
  solto no SD. Os 420 PNGs vão no repositório dentro de
  `tools/sprites.zip` e o GitHub Actions extrai para
  `romfs/sprites/` antes de compilar, exigindo exatamente 420 PNGs;
  se o zip sumir ou vier incompleto, o build falha.
- Tema preto+roxo desenhado por código (fundo sólido); os fundos
  antigos (`gfx/top.png` / `gfx/bottom.png`) continuam no atlas,
  mas a v0.3 não os desenha. O logo `gfx/logo_team.png` entrou ao
  fim do atlas (índice 2) e é a abertura da v0.3.2.

## Segurança do save

- A camada de save é **isolada** em `source/save.c` / `source/save.h`,
  com máquina de estados (não verificado → somente leitura → … →
  backup → escrevendo → verificando → restaurando/concluído).
- Hoje ela roda só em **diagnóstico somente-leitura**: conta os
  sprites embutidos e informa que o formato não está confirmado.
  Não abre o save, não abre extdata, não escreve em arquivo nenhum.
- Nenhum acesso ao extdata é feito nesta versão. A pesquisa já
  identificou os Title IDs EUR/USA e seus extdata, mas layout,
  offsets e a transformação do inventário continuam sem confirmação;
  portanto a escrita permanece bloqueada.
- Quando o formato for confirmado e testado em **save descartável**,
  a escrita seguirá esta ordem, sem pular etapa: validar
  assinatura/versão/tamanho (formato desconhecido = recusar sem
  escrever) → **backup antes** → montar e validar em memória →
  escrita atômica quando possível, **nunca fora do save** →
  **releitura e verificação** → qualquer falha **restaura o backup**.
- Nunca testar primeiro no personagem principal: sempre Checkpoint +
  save descartável antes, como nos outros homebrews.

## Formato do save — o que falta

- O save do 3DS **não é o `.plr` do PC**; fica no extdata do jogo,
  com arquivos de personagem `.p`, mundo `.w` e `/terrabf.bin` de
  função ainda desconhecida. Existiu um editor (TerraInveditThreedee,
  2016) que mexia no inventário, mas a documentação se perdeu —
  offsets e criptografia **não** serão inventados aqui.
- Próximo passo: amostras controladas de personagem descartável via
  Checkpoint, conforme `docs/formato-save.md`, para isolar layout,
  IDs, quantidades, prefixos e integridade. Só então a escrita será
  habilitada atrás do portão de segurança da camada de save.

## Compatibilidade

- **Todos os modelos da família 3DS**: Old 3DS, Old 3DS XL, New 3DS,
  New 3DS XL, 2DS e New 2DS XL. O RSF usa `SystemMode: 64MB`, o app
  não usa ZL/ZR nem C-stick, não exige efeito 3D e carrega só os
  ícones da página atual da grade (24 texturas pequenas, leve para
  o Old 3DS).
- Requisito: console com CFW (Luma3DS). Funciona 100% offline.

## Build

- Compilação real no **GitHub Actions**
  (`.github/workflows/build.yml`, imagem `devkitpro/devkitarm`):
  valida RSF/arte, extrai e confere os 420 PNGs de
  `tools/sprites.zip`, roda `make` (`.3dsx` + `.smdh`) e monta
  o `.cia` com bannertool + makerom. O artefato final traz
  `TerrariaEditor3DS.3dsx`, `.smdh` e `.cia`, com SHA-256 no log.
- UniqueId **0xFF404**, ProductCode `CTR-P-TE3D`
  (`TerrariaEditor3DSReal.rsf`). O makerom monta o RomFS a partir do
  diretório `romfs/` (RSF `RomFs.RootPath`) — nunca passar um
  `romfs.bin` pré-gerado, que ele rejeita por faltar o cabeçalho IVFC.
- O cache do Actions guarda **só `tools/bin/`** (bannertool/makerom).
  Cachear `tools/` inteiro restauraria um `sprites.zip` antigo por
  cima do novo — não fazer.
- Checagem local (sintaxe com stubs + travas de segurança, sem
  compilar o app): `sh tools/check_sintaxe.sh`.

## Arquivos para upload web (por pasta)

Subir só o que o build usa — as pastas de opções de arte
(`banner-opcoes/`, `icon-opcoes/`) e os `banner-antes-*.png` ficam
**fora** do repositório:

- **Raiz:** `README.md`, `Makefile`, `TerrariaEditor3DSReal.rsf`,
  `banner.png` (256×128, arte final), `banner.wav` (som do banner,
  22050 Hz mono ~2,8 s), `icon.png` (48×48, arte final)
- **`.github/workflows/`:** `build.yml`
- **`source/`:** `main.c`, `audio.c`, `audio.h`, `itens_gerados.h`,
  `save.c`, `save.h`, `sprite.c`, `sprite.h`, `lodepng.c`, `lodepng.h`
- **`romfs/`:** só `bgm.wav` (BGM embutida, 22050 Hz mono); os
  sprites continuam indo só dentro de `tools/sprites.zip`
- **`gfx/`:** `sprites.t3s`, `top.png`, `bottom.png`,
  `logo_team.png` (logo Team Darkness Metal da abertura, índice 2
  do atlas, ao fim para não deslocar top/bottom)
- **`tools/`:** `check_sintaxe.sh`, `sprites.zip`, `gerar_itens.py`,
  `verificar_sprites.py`; **`tools/stubs/`:** `3ds.h`, `citro2d.h`,
  `sprites_t3x.h`
- **`docs/`:** `formato-save.md`, `itens-e-sprites.md`,
  `upload-github.md` (roteiro de upload/verificação);
  **`data/`:** `itens.csv` (referência — o Makefile não embute nada
  de `data/`)
- **Não subir:** `banner-opcoes/`, `icon-opcoes/`,
  `banner-antes-preto-roxo.png`, `build/`, `romfs/sprites/*.png`
  soltos (os sprites vão só dentro de `tools/sprites.zip`; de
  `romfs/` sobe **só** o `bgm.wav`)

## Como instalar (quando o build ficar verde)

1. Baixe o artefato da aba **Actions** do repositório.
2. **.cia (recomendado):** se já tiver uma versão instalada,
   **desinstale o `.cia` antigo primeiro** e só então copie o novo
   para o cartão SD e instale com o **FBI** (nunca por cima).
   O ícone aparece no HOME Menu.
3. **.3dsx:** copie o `.3dsx` e o `.smdh` para
   `sdmc:/3ds/TerrariaEditor3DS/` e abra pelo Homebrew Launcher.

## Limitações conhecidas (v0.3.2)

- **Build atual aguardando teste no 3DS real** — uma versão
  anterior da grade já foi testada no console (foi o retorno dela
  que pediu os ícones reconhecíveis, os botões de categoria e a
  lupa); ícones novos, botões, lupa, som e o polimento da v0.3.1
  ainda precisam da confirmação no aparelho.
- **Não lê nem escreve save** — escrita bloqueada até o formato ser
  confirmado (ver acima). É de propósito.
- Parte dos nomes ainda está em inglês na base gerada (pt-BR só
  onde confirmado); tradução completa é trabalho da frente de dados.
- Sem edição de baús do mundo — escopo é o inventário do personagem.
