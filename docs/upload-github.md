# Upload e verificação do build — Terraria Editor 3DS

Este roteiro é para o agente principal executar pela interface web do
GitHub, no Environment 1 já autenticado. Não usar o conector/MCP para
escrita (retorna 403). Repositório:
`https://github.com/DarknessMetal7/Terraria-Editor-3DS`, branch `main`.

## Atualização — polimento de uso v0.3.1 (2026-12-12)

Só uso/visual, sem tocar em save, sons, ícones nem base de itens:
**B** na lista limpa a busca (ou volta para Todos), barrinha ciano
de progresso da rolagem na grade, cima/baixo sem trocar de coluna
na última linha incompleta, segurar o toque nos botões −/+ da
confirmação repete (só se o toque começou nessa tela). A escrita
no save continua **bloqueada**; `source/save.c`/`save.h` não
mudaram. Imagens do resultado regeneradas em
`mockups/resultado/` (não sobem).

Enviar **uma pasta por submissão**, nesta ordem, `source/` por
último (só o build do HEAD final importa):

1. `docs/` — `upload-github.md` (este roteiro),
   `itens-e-sprites.md` (seção de integração atualizada: já está
   integrada, sem os passos antigos).
   Commit: `Terraria Editor 3DS: roteiro do polimento v0.3.1`
2. `tools/` — `check_sintaxe.sh` (trava exata: 420 itens, 2 de
   contorno vermelho, nenhum injetável).
   Commit: `Terraria Editor 3DS: checagem exata dos 420 itens`
3. Raiz — `README.md` (v0.3.1, controle B, estado de teste honesto).
   Commit: `Terraria Editor 3DS: README do polimento v0.3.1`
4. `source/` — **só `main.c`** (polimento acima; nenhum outro
   arquivo de `source/` mudou nesta leva).
   Commit: `Terraria Editor 3DS: B limpa busca, barrinha e toque segurado`

Verificação: igual à seção "Verificação depois do último commit"
abaixo, com o HEAD sendo o commit do passo 4 (`source/`). No
teste no 3DS real: B limpando busca/categoria, barrinha andando
ao rolar as páginas, segurar −/+ por toque repetindo a
quantidade, e o resto igual (grade, botões, lupa, BGM, banner).

## Atualização — som: BGM em loop + banner.wav (2026-12-12)

Sons criados por nós, escolhidos pelo Guigo: BGM "terraria-animada"
em loop (NDSP) na tela principal — pausa nas outras telas e no
teclado de busca, retoma do mesmo ponto — e som de banner no HOME
Menu (só com o `.cia` instalado, não pelo `.3dsx`). A escrita no
save continua **bloqueada**; `source/save.c`/`save.h` não mudaram.

Cada commit dispara um build; só o build do HEAD final importa.
Enviar **uma pasta por submissão**, nesta ordem, com `source/` por
último para o build final já enxergar sons, RSF e workflow novos:

1. `docs/` — `upload-github.md` (este roteiro).
   Commit: `Terraria Editor 3DS: roteiro do som (BGM e banner)`
2. `.github/workflows/` — `build.yml` (valida `banner.wav` e
   `romfs/bgm.wav` em 22050 Hz mono 16 bits, banner ≤ 3 s, e
   `dsp::DSP` no RSF; o passo do `.cia` usa `banner.wav` no
   bannertool no lugar do `silent.wav` gerado).
   Commit: `Terraria Editor 3DS: build com banner.wav e validacao dos sons`
3. `tools/` — `check_sintaxe.sh` (mesmas validações de som/RSF).
   Commit: `Terraria Editor 3DS: checagem local dos sons`
4. `tools/stubs/` — `3ds.h` (stubs NDSP p/ a checagem local; não
   afetam o build real).
   Commit: `Terraria Editor 3DS: stubs NDSP p/ checagem local`
5. `romfs/` — **só `bgm.wav`** (591 KB, 22050 Hz mono, ~13,7 s;
   convertido de `sons/terraria-animada.wav`, que era 44100 Hz).
   Não subir `romfs/sprites/*.png` soltos (continuam só no
   `tools/sprites.zip`).
   Commit: `Terraria Editor 3DS: BGM embutida no romfs`
6. Raiz — `banner.wav` (121 KB, 22050 Hz mono, ~2,8 s; cópia
   idêntica de `sons/banner-terraria.wav`), `README.md`,
   `TerrariaEditor3DSReal.rsf` (ganhou `dsp::DSP` no
   ServiceAccessControl — sem isso o `.cia` não acessa o DSP e a
   BGM não toca; UniqueId/SystemMode/RomFs inalterados).
   Commit: `Terraria Editor 3DS: som do banner e dsp no RSF`
7. `source/` — `audio.c` e `audio.h` (novos: NDSP, um wavebuf com
   loop por hardware, valida o WAV e falha em silêncio se algo
   estiver errado), `main.c` (inicia a BGM após o `romfsInit`,
   pausa fora da tela principal e no teclado, encerra ao sair).
   Commit: `Terraria Editor 3DS: BGM em loop na tela principal`

Atenção à ordem: se `source/` subir antes de `romfs/bgm.wav`,
`banner.wav`, RSF e workflow, o build intermediário falha (a
validação exige os sons) — é esperado; o que importa é o HEAD do
passo 7 ficar verde. Se o passo 5 (`romfs/bgm.wav`) não entrar, o
build final falha na validação em vez de sair sem música.

Verificação: igual à seção "Verificação depois do último commit"
abaixo, com o HEAD sendo o commit do passo 7 (`source/`). No teste
no 3DS real: BGM tocando em loop na grade, pausando na confirmação/
diagnóstico/busca e retomando ao voltar; som do banner só com o
`.cia` instalado, ao destacar o ícone no HOME Menu.

## Atualização — ícones reconhecíveis, botões de categoria e lupa (2026-12-11, após teste real)

O repositório já existe e o workflow já está nele, então **cada
commit dispara um build**; só o build do HEAD final importa. Enviar
**uma pasta por submissão**, nesta ordem, com `source/` por último
para o build final já enxergar ícones e docs novos:

1. `docs/` — `upload-github.md`, `itens-e-sprites.md`.
   Commit: `Terraria Editor 3DS: docs dos icones reconheciveis e botoes`
2. `tools/` — `sprites.zip` (420 ícones redesenhados, fiéis a cada
   item; os 2 que não existem no 3DS sem moldura assada),
   `gerar_itens.py`.
   Commit: `Terraria Editor 3DS: icones reconheciveis de cada item`
3. `tools/stubs/` — `3ds.h`, `citro2d.h` (stubs da checagem local
   ganharam swkbd/C2D_DrawLine; não afetam o build real).
   Commit: `Terraria Editor 3DS: stubs com swkbd p/ checagem local`
4. Raiz — `README.md` (substituir o existente).
   Commit: `Terraria Editor 3DS: README dos botoes e da lupa`
5. `source/` — `main.c` (botões de categoria tocáveis, botão lupa
   com teclado do sistema swkbd, Y como atalho).
   Commit: `Terraria Editor 3DS: botoes de categoria e lupa com teclado do 3DS`

O cache do Actions guarda só `tools/bin/`, então o `sprites.zip`
novo não é sobrescrito por cache antigo. Atenção: se o passo 2
(`tools/`) não entrar, o build final compila com os ícones antigos
— conferir o HEAD e o conteúdo antes de mandar o link.

## Não enviar

- `mockups/` (inclui `mockups/resultado/` — imagens do resultado
  para o Guigo ver antes do teste, não vão ao repositório);
- `banner-opcoes/`, `icon-opcoes/`, `banner-antes-preto-roxo.png`;
- `source/itens.h` (lista inicial substituída pela base gerada);
- `romfs/sprites/*.png` e `romfs/sprites/manifesto.csv` soltos — os
  420 PNGs vão somente dentro de `tools/sprites.zip` e o workflow os
  extrai para `romfs/sprites/`, exigindo exatamente 420;
- banner/ícone/RSF/Makefile/workflow (nada disso mudou **naquele**
  ajuste de ícones; no ajuste de som de 2026-12-12 eles sobem —
  ver a seção do som no topo deste roteiro);
- `source/sprite.c`, `source/save.c`, `source/save.h`,
  `source/itens_gerados.h` (inalterados neste ajuste);
- qualquer save, dump de extdata ou binário do TerraInveditThreedee.

## Verificação depois do último commit

1. Confirmar na página do repositório que o commit HEAD é o do
   último passo (`source/`) e anotar o SHA curto exibido.
2. Abrir somente para leitura:
   `https://api.github.com/repos/DarknessMetal7/Terraria-Editor-3DS/actions/runs?per_page=3`
3. Conferir se o run mais recente pertence a este repositório e se
   `head_sha` começa com o SHA do commit do último passo. Reportar `id`,
   `head_sha` (7 caracteres), `status` e `conclusion`.
4. Se `status` ainda for `queued`/`in_progress`, aguardar e repetir a
   leitura da API; não confiar apenas em relato visual da página.
5. Se `conclusion` for `success`, o link de download é
   `https://github.com/DarknessMetal7/Terraria-Editor-3DS/actions/runs/<id>`
   e o artefato esperado é `TerrariaEditor3DS` com `.3dsx`, `.smdh`
   e `.cia`. Mandar ao Guigo as imagens de `mockups/resultado/`
   junto do link, antes do teste (regra dele).
6. Se falhar, ler o log do passo que falhou antes de alterar qualquer
   arquivo; corrigir a causa no workspace, reenviar só o arquivo
   alterado pela web e verificar o novo HEAD pela API. Não repetir um
   upload cujo resultado seja desconhecido sem antes conferir o
   repositório.

## Estado de segurança desta versão

A v0.3 navega em grade por 420 itens com ícones originais
embutidos e reconhecíveis, botões de categoria tocáveis, busca pelo
teclado do sistema (lupa/Y), quantidade e máximo por slot, mas
**não lê nem escreve save**. Os dois itens posteriores ao 3DS aparecem igual
aos demais, só com contorno vermelho no quadro, e nunca são
adicionados. A escrita continua bloqueada até as amostras
controladas de `docs/formato-save.md` confirmarem layout,
transformação do inventário, IDs e integridade — falta a região do
jogo do Guigo e os dumps de extdata de personagem descartável TESTE.
