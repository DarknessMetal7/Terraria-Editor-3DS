# Upload e verificação do build — Terraria Editor 3DS

Este roteiro é para o agente principal executar pela interface web do
GitHub, no Environment 1 já autenticado. Não usar o conector/MCP para
escrita (retorna 403). Repositório:
`https://github.com/DarknessMetal7/Terraria-Editor-3DS`, branch `main`.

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
- banner/ícone/RSF/Makefile/workflow (nada disso mudou neste ajuste);
- `source/sprite.c`, `source/save.c`, `source/save.h`,
  `source/itens_gerados.h` (inalterados neste ajuste);
- qualquer save, dump de extdata ou binário do TerraInveditThreedee.

## Verificação depois do último commit

1. Confirmar na página do repositório que o commit HEAD é o do
   passo 5 (`source/`) e anotar o SHA curto exibido.
2. Abrir somente para leitura:
   `https://api.github.com/repos/DarknessMetal7/Terraria-Editor-3DS/actions/runs?per_page=3`
3. Conferir se o run mais recente pertence a este repositório e se
   `head_sha` começa com o SHA do commit do passo 5. Reportar `id`,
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
