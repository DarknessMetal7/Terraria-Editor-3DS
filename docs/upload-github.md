# Upload e verificação do build — Terraria Editor 3DS

Este roteiro é para o agente principal executar pela interface web do
GitHub, no Environment 1 já autenticado. Não usar o conector/MCP para
escrita (retorna 403). Repositório:
`https://github.com/DarknessMetal7/Terraria-Editor-3DS`, branch `main`.

## Ordem obrigatória

Enviar **uma pasta por submissão**, nesta ordem. O workflow vai por
último para o primeiro build já enxergar o projeto completo; antes
dele, os commits não disparam Actions porque o repositório ainda não
tem workflow.

1. `source/` — `main.c`, `itens_gerados.h`, `save.c`, `save.h`,
   `sprite.c`, `sprite.h`, `lodepng.c`, `lodepng.h`.
   Commit: `Terraria Editor 3DS: codigo-fonte v0.2`
2. `gfx/` — `sprites.t3s`, `top.png`, `bottom.png`.
   Commit: `Terraria Editor 3DS: fundos das telas`
3. `tools/` — `check_sintaxe.sh`, `sprites.zip`, `gerar_itens.py`,
   `verificar_sprites.py`.
   Commit: `Terraria Editor 3DS: ferramentas e icones embutidos`
4. `tools/stubs/` — `3ds.h`, `citro2d.h`, `sprites_t3x.h`.
   Commit: `Terraria Editor 3DS: stubs de checagem`
5. `docs/` — `formato-save.md`, `itens-e-sprites.md`,
   `upload-github.md`.
   Commit: `Terraria Editor 3DS: documentacao do formato e dos itens`
6. `data/` — `itens.csv`.
   Commit: `Terraria Editor 3DS: base de itens`
7. Raiz — `README.md` (substituir o existente), `Makefile`,
   `TerrariaEditor3DSReal.rsf`, `banner.png`, `icon.png`.
   Commit: `Terraria Editor 3DS: v0.2 com lista, icones e escrita bloqueada`
8. `.github/workflows/` — `build.yml`.
   Commit: `Terraria Editor 3DS: build no GitHub Actions`

## Não enviar

- `banner-opcoes/`, `icon-opcoes/`, `banner-antes-preto-roxo.png`;
- `source/itens.h` (lista inicial substituída pela base gerada);
- `romfs/sprites/*.png` e `romfs/sprites/manifesto.csv` soltos — os
  420 PNGs vão somente dentro de `tools/sprites.zip` e o workflow os
  extrai para `romfs/sprites/`, exigindo exatamente 420;
- qualquer save, dump de extdata ou binário do TerraInveditThreedee.

## Verificação depois do último commit

1. Confirmar na página do repositório que o commit HEAD é o do
   workflow e anotar o SHA curto exibido.
2. Abrir somente para leitura:
   `https://api.github.com/repos/DarknessMetal7/Terraria-Editor-3DS/actions/runs?per_page=3`
3. Conferir se o run mais recente pertence a este repositório e se
   `head_sha` começa com o SHA do commit do workflow. Reportar `id`,
   `head_sha` (7 caracteres), `status` e `conclusion`.
4. Se `status` ainda for `queued`/`in_progress`, aguardar e repetir a
   leitura da API; não confiar apenas em relato visual da página.
5. Se `conclusion` for `success`, o link de download é
   `https://github.com/DarknessMetal7/Terraria-Editor-3DS/actions/runs/<id>`
   e o artefato esperado é `TerrariaEditor3DS` com `.3dsx`, `.smdh`
   e `.cia`.
6. Se falhar, ler o log do passo que falhou antes de alterar qualquer
   arquivo; corrigir a causa no workspace, reenviar só o arquivo
   alterado pela web e verificar o novo HEAD pela API. Não repetir um
   upload cujo resultado seja desconhecido sem antes conferir o
   repositório.

## Estado de segurança desta versão

A v0.2 navega por 420 itens, mostra ícone original embutido,
quantidade e máximo por slot, mas **não lê nem escreve save**. Os
dois itens posteriores ao 3DS ficam só de vitrine. A escrita continua
bloqueada até as amostras controladas de `docs/formato-save.md`
confirmarem layout, transformação do inventário, IDs e integridade.
