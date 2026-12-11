/* Terraria Editor 3DS — sprite do item selecionado (embutido)
 * por DarknessMetal7.
 *
 * Os sprites dos itens vao EMBUTIDOS no .cia/.3dsx, em
 * romfs:/sprites/NNNN.png; o caminho de cada item vem do campo
 * `sprite` da base gerada (source/itens_gerados.h).
 * Os PNGs nao vao soltos no repositorio: vao em tools/sprites.zip e
 * o GitHub Actions extrai para romfs/sprites/ antes do make
 * (ver .github/workflows/build.yml).
 *
 * So UMA textura viva por vez (a do item selecionado), liberada ao
 * trocar de item — leve para o Old 3DS. Sem o PNG, ok == 0 e a UI
 * desenha um placeholder; o app funciona igual, so com texto.
 * Mesmo pipeline dos projetos irmaos (lodepng + blocos 8x8 Morton),
 * ja usado no Pokemon Comparator/Pokedex. */
#pragma once

#include <3ds.h>
#include <citro2d.h>

typedef struct {
    C2D_Image img; /* valido so se ok != 0 */
    int ok;
    char caminho[96]; /* caminho carregado (evita recarregar) */
} SpriteItem;

/* Carrega o sprite do caminho romfs:/... dado. Se ja for o mesmo
 * caminho carregado, nao faz nada. Retorna 1 se ha sprite,
 * 0 se placeholder. */
int sprite_item_carregar(const char *caminho_romfs, SpriteItem *sp);

/* Libera a textura (se houver) e zera a struct. */
void sprite_item_liberar(SpriteItem *sp);
