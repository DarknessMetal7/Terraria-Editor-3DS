/* Terraria Editor 3DS — sprite do item selecionado (embutido)
 * por DarknessMetal7. Ver sprite.h.
 *
 * Pipeline (mesmo dos projetos irmaos, verificado neles): o lodepng
 * decodifica o PNG para RGBA8 (linha 0 = topo); o 3DS guarda
 * texturas em blocos 8x8 (ordem de Morton), entao os pixels sao
 * reescritos nessa ordem, com conversao RGBA -> ABGR via
 * __builtin_bswap32 em cada pixel (sem isso as cores saem lavadas/
 * cinza — bug conhecido da familia, corrigido aqui na v0.3).
 * A textura tem dimensoes potencia de 2
 * (min. 64, max. 1024) e a subtextura aponta so para a regiao
 * usada. UVs: top=1.0f, bottom=1-h/th (padrao citro2d/tex3ds). */
#include "sprite.h"
#include "lodepng.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SPRITE_TEX_MIN 64
#define SPRITE_TEX_MAX 1024

static u32 pot_acima(u32 n) {
    u32 p = SPRITE_TEX_MIN;
    while (p < n && p < SPRITE_TEX_MAX) p <<= 1;
    return p;
}

static int tentar_carregar(const char *path, SpriteItem *sp) {
    unsigned char *rgba = NULL;
    unsigned w = 0, h = 0;
    unsigned erro;
    C3D_Tex *tex;
    Tex3DS_SubTexture *sub;
    u32 tw, th, i, j;

    erro = lodepng_decode32_file(&rgba, &w, &h, path);
    if (erro != 0 || rgba == NULL || w == 0 || h == 0 ||
        w > SPRITE_TEX_MAX || h > SPRITE_TEX_MAX) {
        free(rgba);
        return 0;
    }

    tw = pot_acima(w);
    th = pot_acima(h);
    tex = (C3D_Tex *)malloc(sizeof(C3D_Tex));
    sub = (Tex3DS_SubTexture *)malloc(sizeof(Tex3DS_SubTexture));
    if (tex == NULL || sub == NULL) {
        free(tex); free(sub); free(rgba);
        return 0;
    }
    if (C3D_TexInit(tex, (u16)tw, (u16)th, GPU_RGBA8) == false) {
        free(tex); free(sub); free(rgba);
        return 0;
    }
    C3D_TexSetFilter(tex, GPU_NEAREST, GPU_NEAREST);
    memset(tex->data, 0, (size_t)tw * th * sizeof(u32));

    for (j = 0; j < h; j++) {
        for (i = 0; i < w; i++) {
            u32 off = ((((j >> 3) * (tw >> 3) + (i >> 3)) << 6) +
                       ((i & 1) | ((j & 1) << 1) | ((i & 2) << 1) | ((j & 2) << 2) |
                        ((i & 4) << 2) | ((j & 4) << 3)));
            /* RGBA (lodepng) -> ABGR (textura do 3DS) */
            ((u32 *)tex->data)[off] =
                __builtin_bswap32(((u32 *)rgba)[(size_t)j * w + i]);
        }
    }
    free(rgba);
    C3D_TexFlush(tex);

    sub->width = (float)w;
    sub->height = (float)h;
    sub->left = 0.0f;
    sub->top = 1.0f;
    sub->right = (float)w / (float)tw;
    sub->bottom = 1.0f - ((float)h / (float)th);

    sp->img.tex = tex;
    sp->img.subtex = sub;
    sp->ok = 1;
    return 1;
}

int sprite_item_carregar(const char *caminho_romfs, SpriteItem *sp) {
    if (caminho_romfs == NULL || caminho_romfs[0] == '\0' || sp == NULL)
        return 0;
    if (strcmp(sp->caminho, caminho_romfs) == 0) return sp->ok;

    sprite_item_liberar(sp);
    snprintf(sp->caminho, sizeof(sp->caminho), "%s", caminho_romfs);
    return tentar_carregar(caminho_romfs, sp);
}

void sprite_item_liberar(SpriteItem *sp) {
    if (sp == NULL) return;
    if (sp->img.tex != NULL) {
        C3D_TexDelete(sp->img.tex);
        free(sp->img.tex);
    }
    if (sp->img.subtex != NULL) free((void *)sp->img.subtex);
    memset(sp, 0, sizeof(*sp));
}
