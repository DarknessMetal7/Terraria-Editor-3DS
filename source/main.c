/* Terraria Editor 3DS — v0.2 (UI completa, escrita BLOQUEADA)
 * por DarknessMetal7.
 *
 * O que esta versao FAZ: lista de itens do Terraria 3DS em pt-BR,
 * categorias, navegacao rapida (pagina + segurar p/ repetir + toque),
 * quantidade por item (-/+ , -10/+10, maximo do slot), tela de
 * confirmacao, tela de diagnostico e sprite embutido do item
 * selecionado quando o PNG existe em romfs:/sprites/<slug>.png.
 *
 * O que esta versao NAO FAZ (de proposito): nao le nem escreve save
 * nenhum. O formato do save do Terraria 3DS ainda nao foi confirmado
 * (ver source/save.h e README). Confirmar na tela de confirmacao
 * chama a camada de save isolada, que recusa sem escrever nada e
 * explica o motivo. E seguranca, nao bug.
 *
 * Regras do usuario aplicadas aqui:
 * - so itens que existem de verdade na versao 3DS (era 1.2.x);
 * - quantidade nunca acima do maximo do jogo por slot;
 * - sprites embutidos no app (romfs), sem download extra;
 * - todos os modelos 3DS (SystemMode 64MB no RSF), sem ZL/ZR,
 *   sem C-stick e sem 3D obrigatorio;
 * - tudo em pt-BR (textos na tela em ASCII, sem depender de fonte
 *   com acentos: "Pocao" = "Poção", "Bau" = "Baú").
 *
 * Controles:
 *   Lista:      Cima/Baixo navegar (segurar repete) - Esq/Dir pagina
 *               L/R categoria - A confirmar item - SELECT diagnostico
 *               toque: seleciona / toca de novo p/ confirmar
 *               toque no titulo da categoria: troca de categoria
 *   Confirmar:  Esq/Dir -1/+1 - Baixo/Cima -10/+10 - Y maximo
 *               X zerar p/ 1 - A confirmar - B voltar
 *               toque nos botoes da tela de baixo tambem funciona
 *   Diagnostico/Resultado: B ou A volta
 *   START: sair
 */

#pragma GCC diagnostic ignored "-Wmisleading-indentation"
#pragma GCC diagnostic ignored "-Wunused-but-set-variable"
#pragma GCC diagnostic ignored "-Wunused-variable"
#pragma GCC diagnostic ignored "-Wunused-function"
#pragma GCC diagnostic ignored "-Wformat"

#include <3ds.h>
#include <citro2d.h>
#include "itens_gerados.h"
#include "save.h"
#include "sprite.h"
#include "sprites_t3x.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* romfsInit/romfsExit existem no <3ds.h> real do devkitARM; o stub
 * de checagem no PC nao os declara. */
Result romfsInit(void);
Result romfsExit(void);

#define COL_BG     C2D_Color32(0x10, 0x18, 0x2E, 0xFF)
#define COL_PANEL  C2D_Color32(0x00, 0x00, 0x00, 0xB8)
#define COL_GREEN  C2D_Color32(0x33, 0xDD, 0x66, 0xFF)
#define COL_YELLOW C2D_Color32(0xFF, 0xD9, 0x4D, 0xFF)
#define COL_WHITE  C2D_Color32(0xFF, 0xFF, 0xFF, 0xFF)
#define COL_GRAY   C2D_Color32(0xB0, 0xB8, 0xC8, 0xFF)
#define COL_RED    C2D_Color32(0xFF, 0x55, 0x55, 0xFF)
#define COL_CYAN   C2D_Color32(0x4D, 0xD9, 0xFF, 0xFF)
#define COL_SEL    C2D_Color32(0x33, 0xDD, 0x66, 0x55)
#define COL_BTN    C2D_Color32(0x1E, 0x2E, 0x4A, 0xFF)

#define BOT_ROWS 11
#define BOT_STEP 15
#define BOT_LIST_Y 30

/* chave = string em itens.h; rotulo = texto bonito na tela */
/* chaves = categorias de source/itens_gerados.h (base gerada) */
static const struct { const char *chave; const char *rotulo; } CATEGORIAS[] = {
    {NULL,           "Todas"},
    {"Ferramentas",  "Ferramentas"},
    {"Armas",        "Armas"},
    {"Blocos",       "Blocos"},
    {"Pocoes",       "Pocoes"},
    {"Material",     "Materiais"},
    {"Equipamentos", "Equipamentos"},
    {"Diversos",     "Diversos"},
};
#define NUM_CATEGORIAS ((int)(sizeof(CATEGORIAS) / sizeof(CATEGORIAS[0])))

typedef enum { TELA_LISTA, TELA_CONFIRMAR, TELA_DIAGNOSTICO, TELA_RESULTADO } Tela;

static C2D_TextBuf textBuf = NULL;
static C2D_SpriteSheet sheet = NULL;
static int temFundo = 0;
static C2D_Image imgTop, imgBot;
static SpriteItem spriteItem;

static Tela tela = TELA_LISTA;
static int filtro[NUM_ITENS_GERADOS];
static int numFiltro = 0;
static int sel = 0;                 /* posicao no filtro */
static int cat = 0;                 /* 0 = Todas */
static int qtdPorItem[NUM_ITENS_GERADOS];   /* quantidade lembrada por item */
static char resultadoTitulo[64];
static char resultadoTexto[256];

static void drawTextEscala(float x, float y, const char *s, u32 color,
                           float escala) {
    C2D_Text t;
    if (textBuf == NULL || s == NULL || s[0] == '\0') return;
    C2D_TextBufClear(textBuf);
    C2D_TextParse(&t, textBuf, s);
    C2D_TextOptimize(&t);
    C2D_DrawText(&t, C2D_WithColor, x, y, 0.5f, escala, escala, color);
}

static void drawText(float x, float y, const char *s, u32 color) {
    drawTextEscala(x, y, s, color, 0.5f);
}

/* texto com quebras de linha manuais (\n), linha a linha */
static void drawTextLinhas(float x, float y, const char *s, u32 color,
                           float passo) {
    char buf[256];
    char *linha;
    snprintf(buf, sizeof(buf), "%s", s ? s : "");
    linha = buf;
    for (;;) {
        char *quebra = strchr(linha, '\n');
        if (quebra != NULL) *quebra = '\0';
        drawText(x, y, linha, color);
        y += passo;
        if (quebra == NULL) break;
        linha = quebra + 1;
    }
}

static const ItemTerrariaGerado *itemSel(void) {
    return &ITENS_GERADOS[filtro[sel]];
}

static int qtdSel(void) {
    int q = qtdPorItem[filtro[sel]];
    if (q < 1) q = 1;
    if (q > itemSel()->maxStack) q = itemSel()->maxStack;
    return q;
}

static void definirQtd(int q) {
    int mx = itemSel()->maxStack;
    if (q < 1) q = 1;
    if (q > mx) q = mx;
    qtdPorItem[filtro[sel]] = q;
}

static void rebuildFiltro(void) {
    numFiltro = 0;
    for (int i = 0; i < (int)NUM_ITENS_GERADOS; i++) {
        if (CATEGORIAS[cat].chave == NULL ||
            strcmp(ITENS_GERADOS[i].categoria, CATEGORIAS[cat].chave) == 0)
            filtro[numFiltro++] = i;
    }
    if (sel >= numFiltro) sel = numFiltro - 1;
    if (sel < 0) sel = 0;
}

static void moverSel(int delta, int circular) {
    sel += delta;
    if (circular) {
        if (sel < 0) sel = numFiltro - 1;
        if (sel >= numFiltro) sel = 0;
    } else {
        if (sel < 0) sel = 0;
        if (sel >= numFiltro) sel = numFiltro - 1;
    }
}

/* segurar p/ repetir: dispara no toque, depois de ~0,35s repete */
static int repetirFrames = 0;
static int acionou(u32 kDown, u32 kHeld, u32 mascara) {
    if (kDown & mascara) return 1;
    if ((kHeld & mascara) && repetirFrames > 21 && (repetirFrames % 4) == 0)
        return 1;
    return 0;
}

static int tocouEm(touchPosition tp, float x, float y, float w, float h) {
    return tp.px >= x && tp.px < x + w && tp.py >= y && tp.py < y + h;
}

/* botoes da tela de confirmacao (tela de baixo): mesma geometria
 * p/ desenhar e p/ testar o toque */
typedef struct { float x, y, w, h; const char *rotulo; int acao; } Botao;
enum { BTN_MENOS, BTN_MAIS, BTN_MAX, BTN_VOLTAR, BTN_CONFIRMAR };
static const Botao BOTOES[] = {
    { 16,  70,  64, 44, "-",         BTN_MENOS},
    { 92,  70,  64, 44, "+",         BTN_MAIS},
    {168,  70,  64, 44, "MAX",       BTN_MAX},
    {244,  70,  64, 44, "Voltar",    BTN_VOLTAR},
    { 16, 130, 292, 44, "CONFIRMAR", BTN_CONFIRMAR},
};
#define NUM_BOTOES ((int)(sizeof(BOTOES) / sizeof(BOTOES[0])))

static void confirmar(void) {
    const ItemTerrariaGerado *it = itemSel();
    if (it->vitrine) {
        /* regra showcase: nao existe no 3DS, nunca injetavel */
        snprintf(resultadoTitulo, sizeof(resultadoTitulo), "Item de vitrine");
        snprintf(resultadoTexto, sizeof(resultadoTexto),
                 "%s nao existe na versao 3DS.\n"
                 "Fica so de vitrine, nunca e injetado.", it->nome);
        tela = TELA_RESULTADO;
        return;
    }
    SaveResultado r = save_solicitar_adicionar(it->nome, qtdSel(),
                                               it->maxStack);
    if (r == SAVE_OK) {
        snprintf(resultadoTitulo, sizeof(resultadoTitulo), "Adicionado!");
        snprintf(resultadoTexto, sizeof(resultadoTexto), "%d x %s",
                 qtdSel(), it->nome);
    } else {
        snprintf(resultadoTitulo, sizeof(resultadoTitulo),
                 "Nao foi possivel adicionar");
        snprintf(resultadoTexto, sizeof(resultadoTexto), "%s",
                 save_diagnostico()->mensagem);
    }
    tela = TELA_RESULTADO;
}

static void desenharFundo(C3D_RenderTarget *alvo, int cima) {
    C2D_TargetClear(alvo, COL_BG);
    C2D_SceneBegin(alvo);
    if (temFundo)
        C2D_DrawImageAt(cima ? imgTop : imgBot, 0.0f, 0.0f, 0.0f, NULL,
                        1.0f, 1.0f);
}

static void desenharSpriteOuPlaceholder(float x, float y, float lado) {
    const ItemTerrariaGerado *it = itemSel();
    C2D_DrawRectSolid(x - 4, y - 4, 0, lado + 8, lado + 8, COL_PANEL);
    if (spriteItem.ok && spriteItem.img.subtex != NULL) {
        float w = spriteItem.img.subtex->width;
        float h = spriteItem.img.subtex->height;
        float escala = lado / (w > h ? w : h);
        float dx = x + (lado - w * escala) / 2.0f;
        float dy = y + (lado - h * escala) / 2.0f;
        C2D_DrawImageAt(spriteItem.img, dx, dy, 0.5f, NULL, escala, escala);
    } else {
        /* placeholder honesto: sem PNG embutido p/ este item ainda */
        char inicial[2] = {it->nome[0], '\0'};
        C2D_DrawRectSolid(x, y, 0, lado, lado, COL_BTN);
        drawTextEscala(x + lado / 2.0f - 8, y + lado / 2.0f - 14,
                       inicial, COL_YELLOW, 0.9f);
        drawText(x + 2, y + lado + 8, "sem sprite", COL_GRAY);
    }
}

static void desenharTopoLista(void) {
    const ItemTerrariaGerado *it = itemSel();
    char linha[160];
    C2D_DrawRectSolid(8, 10, 0, 384, 168, COL_PANEL);
    C2D_DrawRectSolid(8, 10, 0, 384, 3, COL_GREEN);
    drawTextEscala(12, 16, "Terraria Editor 3DS", COL_YELLOW, 0.65f);
    desenharSpriteOuPlaceholder(312, 44, 64);
    drawTextEscala(12, 48, it->nome, COL_WHITE, 0.62f);
    snprintf(linha, sizeof(linha), "Categoria: %s%s", it->categoria,
             it->vitrine ? "  [VITRINE - nao existe no 3DS]" : "");
    drawText(12, 76, linha, COL_GRAY);
    snprintf(linha, sizeof(linha), "Quantidade: %d / max %d por slot",
             qtdSel(), it->maxStack);
    drawText(12, 96, linha, COL_CYAN);
    /* barra da quantidade em relacao ao maximo do slot */
    C2D_DrawRectSolid(12, 118, 0, 280, 8, COL_BTN);
    if (it->maxStack > 0)
        C2D_DrawRectSolid(12, 118, 0,
                          280.0f * (float)qtdSel() / (float)it->maxStack,
                          8, COL_GREEN);
    drawText(12, 136, "A: confirmar item    L/R: categoria", COL_GRAY);
    drawText(12, 152, "SELECT: diagnostico do save", COL_GRAY);
    drawText(12, 196, "Escrita em save: BLOQUEADA (formato em estudo)",
             COL_RED);
    drawText(12, 216, "por DarknessMetal7", COL_GRAY);
}

static void desenharBaixoLista(void) {
    char linha[160];
    int start = sel - sel % BOT_ROWS;
    C2D_DrawRectSolid(0, 0, 0, 320, 24, COL_PANEL);
    snprintf(linha, sizeof(linha), "< %s >  (%d itens)   %d/%d",
             CATEGORIAS[cat].rotulo, numFiltro, sel + 1, numFiltro);
    drawText(8, 5, linha, COL_YELLOW);
    for (int r = 0; r < BOT_ROWS; r++) {
        int idx = start + r;
        if (idx >= numFiltro) break;
        float y = BOT_LIST_Y + r * BOT_STEP;
        const ItemTerrariaGerado *li = &ITENS_GERADOS[filtro[idx]];
        if (idx == sel)
            C2D_DrawRectSolid(4, y - 2, 0, 312, 14, COL_SEL);
        snprintf(linha, sizeof(linha), "%s%s  (max %d)",
                 li->vitrine ? "[VITRINE] " : "", li->nome, li->maxStack);
        drawText(8, y, linha,
                 li->vitrine ? COL_RED : (idx == sel ? COL_WHITE : COL_GRAY));
    }
    drawText(8, 222, "Cima/Baixo: navegar  Esq/Dir: pagina  A: abrir",
             COL_GRAY);
}

static void desenharTopoConfirmar(void) {
    const ItemTerrariaGerado *it = itemSel();
    char linha[160];
    C2D_DrawRectSolid(8, 10, 0, 384, 190, COL_PANEL);
    C2D_DrawRectSolid(8, 10, 0, 384, 3, COL_YELLOW);
    drawTextEscala(12, 16, "Confirmar item", COL_YELLOW, 0.65f);
    desenharSpriteOuPlaceholder(312, 44, 64);
    drawTextEscala(12, 48, it->nome, COL_WHITE, 0.62f);
    snprintf(linha, sizeof(linha), "Quantidade: %d  (max %d por slot)",
             qtdSel(), it->maxStack);
    drawTextEscala(12, 80, linha, COL_CYAN, 0.6f);
    C2D_DrawRectSolid(12, 108, 0, 280, 10, COL_BTN);
    if (it->maxStack > 0)
        C2D_DrawRectSolid(12, 108, 0,
                          280.0f * (float)qtdSel() / (float)it->maxStack,
                          10, COL_GREEN);
    drawText(12, 132, "Esq/Dir: -1/+1   Baixo/Cima: -10/+10", COL_GRAY);
    drawText(12, 148, "Y: maximo do slot   X: voltar p/ 1", COL_GRAY);
    drawText(12, 172, "Aviso: a escrita esta bloqueada nesta versao;",
             COL_RED);
    drawText(12, 188, "confirmar so mostra o motivo, sem escrever.",
             COL_RED);
}

static void desenharBaixoConfirmar(void) {
    char linha[96];
    snprintf(linha, sizeof(linha), "%s  x%d", itemSel()->nome, qtdSel());
    drawText(16, 24, linha, COL_WHITE);
    drawText(16, 44, "Ajuste a quantidade e confirme:", COL_GRAY);
    for (int i = 0; i < NUM_BOTOES; i++) {
        const Botao *b = &BOTOES[i];
        u32 cor = (b->acao == BTN_CONFIRMAR) ? COL_GREEN : COL_BTN;
        C2D_DrawRectSolid(b->x, b->y, 0, b->w, b->h, cor);
        drawTextEscala(b->x + 10, b->y + 13, b->rotulo,
                       b->acao == BTN_CONFIRMAR ? COL_BG : COL_WHITE,
                       0.55f);
    }
    drawText(16, 196, "A: confirmar   B: voltar", COL_GRAY);
}

static void desenharDiagnostico(void) {
    const SaveDiagnostico *d = save_diagnostico();
    char linha[192];
    C2D_DrawRectSolid(8, 10, 0, 384, 210, COL_PANEL);
    C2D_DrawRectSolid(8, 10, 0, 384, 3, COL_CYAN);
    drawTextEscala(12, 16, "Diagnostico do save", COL_YELLOW, 0.65f);
    snprintf(linha, sizeof(linha), "Estado: %s",
             save_estado_texto(d->estado));
    drawText(12, 48, linha, COL_WHITE);
    snprintf(linha, sizeof(linha), "Formato confirmado: %s",
             d->formato_confirmado ? "sim" : "NAO (em estudo)");
    drawText(12, 68, linha, COL_WHITE);
    snprintf(linha, sizeof(linha), "Escrita habilitada: %s",
             d->escrita_habilitada ? "sim" : "NAO - bloqueada");
    drawText(12, 88, linha, d->escrita_habilitada ? COL_GREEN : COL_RED);
    snprintf(linha, sizeof(linha), "Sprites embutidos: %d PNG(s)%s",
             d->sprites_embutidos,
             d->romfs_ok ? "" : " (romfs nao acessivel)");
    drawText(12, 108, linha, COL_WHITE);
    drawTextLinhas(12, 134, d->mensagem, COL_GRAY, 16);
    drawText(12, 196, "Nenhum arquivo do jogo e lido ou escrito.", COL_GRAY);
}

static void desenharResultado(void) {
    C2D_DrawRectSolid(8, 10, 0, 384, 190, COL_PANEL);
    C2D_DrawRectSolid(8, 10, 0, 384, 3, COL_RED);
    drawTextEscala(12, 16, resultadoTitulo, COL_YELLOW, 0.62f);
    drawTextLinhas(12, 56, resultadoTexto, COL_WHITE, 18);
    drawText(12, 168, "Seu personagem nao foi alterado.", COL_GREEN);
}

int main(int argc, char *argv[]) {
    (void)argc; (void)argv;
    gfxInitDefault();
    C3D_Init(C3D_DEFAULT_CMDBUF_SIZE);
    C2D_Init(C2D_DEFAULT_MAX_OBJECTS);
    C2D_Prepare();
    C3D_RenderTarget *top = C2D_CreateScreenTarget(GFX_TOP, GFX_LEFT);
    C3D_RenderTarget *bot = C2D_CreateScreenTarget(GFX_BOTTOM, GFX_LEFT);
    textBuf = C2D_TextBufNew(4096);

    /* fundos top/bottom embutidos via atlas (gfx/sprites.t3s);
     * se o atlas falhar, a UI usa fundo solido e continua. */
    sheet = C2D_SpriteSheetLoadFromMem(sprites_t3x, sprites_t3x_size);
    if (sheet != NULL) {
        imgTop = C2D_SpriteSheetGetImage(sheet, 0);
        imgBot = C2D_SpriteSheetGetImage(sheet, 1);
        temFundo = (imgTop.tex != NULL && imgBot.tex != NULL);
    }

    romfsInit();
    save_init(); /* diagnostico somente-leitura; nao escreve nada */
    rebuildFiltro();
    sprite_item_carregar(itemSel()->sprite, &spriteItem);

    while (aptMainLoop()) {
        hidScanInput();
        u32 kDown = hidKeysDown();
        u32 kHeld = hidKeysHeld();
        touchPosition tp = {0, 0};
        if (kDown & KEY_TOUCH) hidTouchRead(&tp);
        if (kDown & KEY_START) break;

        if (kHeld & (KEY_DUP | KEY_DDOWN | KEY_DLEFT | KEY_DRIGHT |
                     KEY_CPAD_UP | KEY_CPAD_DOWN))
            repetirFrames++;
        else
            repetirFrames = 0;

        int selAntes = sel;

        if (tela == TELA_LISTA) {
            if (acionou(kDown, kHeld, KEY_DUP | KEY_CPAD_UP)) moverSel(-1, 1);
            if (acionou(kDown, kHeld, KEY_DDOWN | KEY_CPAD_DOWN)) moverSel(1, 1);
            if (kDown & KEY_DLEFT) moverSel(-BOT_ROWS, 0);
            if (kDown & KEY_DRIGHT) moverSel(BOT_ROWS, 0);
            if (kDown & KEY_L) {
                cat = (cat + NUM_CATEGORIAS - 1) % NUM_CATEGORIAS;
                sel = 0; rebuildFiltro();
            }
            if (kDown & KEY_R) {
                cat = (cat + 1) % NUM_CATEGORIAS;
                sel = 0; rebuildFiltro();
            }
            if (kDown & KEY_A) tela = TELA_CONFIRMAR;
            if (kDown & KEY_SELECT) {
                save_reexecutar_diagnostico();
                tela = TELA_DIAGNOSTICO;
            }
            if (kDown & KEY_TOUCH) {
                if (tp.py < 24) { /* titulo da categoria */
                    cat = (cat + 1) % NUM_CATEGORIAS;
                    sel = 0; rebuildFiltro();
                } else if (tp.py >= BOT_LIST_Y &&
                           tp.py < BOT_LIST_Y + BOT_ROWS * BOT_STEP) {
                    int start = sel - sel % BOT_ROWS;
                    int idx = start + (tp.py - BOT_LIST_Y) / BOT_STEP;
                    if (idx < numFiltro) {
                        if (idx == sel) tela = TELA_CONFIRMAR;
                        else sel = idx;
                    }
                }
            }
        } else if (tela == TELA_CONFIRMAR) {
            if (acionou(kDown, kHeld, KEY_DLEFT)) definirQtd(qtdSel() - 1);
            if (acionou(kDown, kHeld, KEY_DRIGHT)) definirQtd(qtdSel() + 1);
            if (acionou(kDown, kHeld, KEY_DDOWN)) definirQtd(qtdSel() - 10);
            if (acionou(kDown, kHeld, KEY_DUP)) definirQtd(qtdSel() + 10);
            if (kDown & KEY_Y) definirQtd(itemSel()->maxStack);
            if (kDown & KEY_X) definirQtd(1);
            if (kDown & KEY_B) tela = TELA_LISTA;
            if (kDown & KEY_A) confirmar();
            if (kDown & KEY_TOUCH) {
                for (int i = 0; i < NUM_BOTOES; i++) {
                    const Botao *b = &BOTOES[i];
                    if (!tocouEm(tp, b->x, b->y, b->w, b->h)) continue;
                    if (b->acao == BTN_MENOS) definirQtd(qtdSel() - 1);
                    else if (b->acao == BTN_MAIS) definirQtd(qtdSel() + 1);
                    else if (b->acao == BTN_MAX) definirQtd(itemSel()->maxStack);
                    else if (b->acao == BTN_VOLTAR) tela = TELA_LISTA;
                    else if (b->acao == BTN_CONFIRMAR) confirmar();
                }
            }
        } else { /* diagnostico / resultado */
            if (kDown & (KEY_B | KEY_A)) tela = TELA_LISTA;
        }

        if (sel != selAntes || tela == TELA_LISTA)
            sprite_item_carregar(itemSel()->sprite, &spriteItem);

        C3D_FrameBegin(0);
        desenharFundo(top, 1);
        if (tela == TELA_LISTA) desenharTopoLista();
        else if (tela == TELA_CONFIRMAR) desenharTopoConfirmar();
        else if (tela == TELA_DIAGNOSTICO) desenharDiagnostico();
        else desenharResultado();

        desenharFundo(bot, 0);
        if (tela == TELA_LISTA) desenharBaixoLista();
        else if (tela == TELA_CONFIRMAR) desenharBaixoConfirmar();
        else drawText(8, 222, "B ou A: voltar", COL_WHITE);
        C3D_FrameEnd(0);
    }

    sprite_item_liberar(&spriteItem);
    if (sheet != NULL) C2D_SpriteSheetFree(sheet);
    if (textBuf != NULL) C2D_TextBufDelete(textBuf);
    romfsExit();
    C2D_Fini();
    C3D_Fini();
    gfxExit();
    return 0;
}
