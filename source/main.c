/* Terraria Editor 3DS — v0.3 (grade estilo PKSM, escrita BLOQUEADA)
 * por DarknessMetal7.
 *
 * Visual (Opcao A da familia, tema preto+roxo): grade de toque na
 * tela de baixo (6 colunas x 4 linhas = 24 itens por pagina, icones
 * 36x36) e o item selecionado GRANDE na tela de cima (icone 96x96
 * num painel 132x132, nome, categoria, quantidade e barra).
 * Fundo SOLIDO preto+roxo de proposito: os fundos top/bottom do
 * atlas nao sao desenhados nesta versao, para o tema dominar e as
 * telas ficarem exatamente como o desenho aprovado.
 *
 * O que esta versao FAZ: lista de itens do Terraria 3DS em pt-BR,
 * categorias, busca por nome (pt-BR e ingles), quantidade por item
 * lembrada (-/+ , -10/+10, maximo do slot), tela de confirmacao,
 * tela de diagnostico e icones originais embutidos (romfs).
 * Os icones da pagina atual ficam num cache de 24 texturas,
 * recarregado quando a pagina ou o filtro muda; o icone grande de
 * cima reusa o slot do cache. Sem PNG, placeholder honesto com a
 * inicial do nome.
 *
 * O que esta versao NAO FAZ (de proposito): nao le nem escreve save
 * nenhum. O formato do save do Terraria 3DS ainda nao foi confirmado
 * (ver source/save.h e README). Confirmar chama a camada de save
 * isolada (save_solicitar_adicionar), que recusa sem escrever nada
 * e explica o motivo. E seguranca, nao bug.
 *
 * Regras do usuario aplicadas aqui:
 * - so itens que existem de verdade na versao 3DS (era 1.2.x);
 * - item que nao existe no 3DS aparece IGUAL aos demais, so com
 *   CONTORNO VERMELHO no quadro (na grade e no painel de cima),
 *   sem nenhum rotulo de texto; ao confirmar, a tela explica que
 *   ele nao existe na versao 3DS e nao pode ser adicionado;
 * - quantidade nunca acima do maximo do jogo por slot;
 * - icones embutidos no app (romfs), sem download extra;
 * - todos os modelos 3DS (SystemMode 64MB no RSF), sem ZL/ZR,
 *   sem C-stick e sem 3D obrigatorio;
 * - tudo em pt-BR (textos na tela em ASCII, sem depender de fonte
 *   com acentos: "Pocao" = "Poção", "Bau" = "Baú").
 *
 * Controles:
 *   Lista:      D-pad/Circle Pad move na grade (esq/dir +-1,
 *               cima/baixo +-6, segurar repete, para nas pontas
 *               sem circular) - L/R categoria - A abrir item
 *               Y buscar - SELECT diagnostico
 *               toque numa celula seleciona, toque de novo abre;
 *               toque no terco esquerdo/direito do cabecalho de
 *               baixo troca de categoria
 *   Busca:      toque nas letras ou D-pad + A; X apaga,
 *               B cancela (restaura a consulta anterior),
 *               OK aplica e volta a lista
 *   Confirmar:  Esq/Dir -1/+1 - Baixo/Cima -10/+10 - Y maximo
 *               X voltar p/ 1 - A confirmar - B voltar
 *               toque nos botoes da tela de baixo tambem funciona
 *   Diagnostico/Resultado: B ou A volta
 *   START: sair (em qualquer tela)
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
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* romfsInit/romfsExit existem no <3ds.h> real do devkitARM; o stub
 * de checagem no PC nao os declara. */
Result romfsInit(void);
Result romfsExit(void);

/* tema preto+roxo (cores exatas do desenho aprovado) */
#define COL_BG         C2D_Color32(0x0B, 0x06, 0x14, 0xFF) /* #0B0614 */
#define COL_PANEL      C2D_Color32(0x1A, 0x0F, 0x2E, 0xFF) /* #1A0F2E */
#define COL_PANEL2     C2D_Color32(0x24, 0x12, 0x43, 0xFF) /* #241243 */
#define COL_ROXO       C2D_Color32(0x9B, 0x4D, 0xFF, 0xFF) /* #9B4DFF */
#define COL_ROXO_CLARO C2D_Color32(0xC7, 0x7D, 0xFF, 0xFF) /* #C77DFF */
#define COL_CIANO      C2D_Color32(0x4D, 0xD9, 0xFF, 0xFF) /* #4DD9FF */
#define COL_AMARELO    C2D_Color32(0xFF, 0xD9, 0x4D, 0xFF) /* #FFD94D */
#define COL_BRANCO     C2D_Color32(0xFF, 0xFF, 0xFF, 0xFF) /* #FFFFFF */
#define COL_CINZA      C2D_Color32(0xB8, 0xAE, 0xC9, 0xFF) /* #B8AEC9 */
#define COL_VERMELHO   C2D_Color32(0xFF, 0x55, 0x55, 0xFF) /* #FF5555 */
#define COL_VERDE      C2D_Color32(0x33, 0xDD, 0x66, 0xFF) /* #33DD66 */
#define COL_BOTAO      C2D_Color32(0x2A, 0x18, 0x50, 0xFF) /* #2A1850 */
#define COL_CELULA     C2D_Color32(0x17, 0x0D, 0x2B, 0xFF) /* #170D2B */
#define COL_CELULA_SEL C2D_Color32(0x3B, 0x1D, 0x6E, 0xFF) /* #3B1D6E */

/* grade da tela de baixo: 6 x 4 = 24 itens por pagina */
#define GRADE_COLS 6
#define GRADE_LINHAS 4
#define POR_PAGINA (GRADE_COLS * GRADE_LINHAS)
#define CELULA_X(col) (4.0f + (col) * 52.0f)
#define CELULA_Y(lin) (30.0f + (lin) * 44.0f)
#define CELULA_W 50.0f
#define CELULA_H 42.0f

#define BUSCA_MAX 20 /* caracteres da consulta */

/* chave = categoria em itens_gerados.h; rotulo = texto na tela */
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

typedef enum {
    TELA_LISTA, TELA_BUSCA, TELA_CONFIRMAR,
    TELA_DIAGNOSTICO, TELA_RESULTADO
} Tela;

static C2D_TextBuf textBuf = NULL;

static Tela tela = TELA_LISTA;
static int filtro[NUM_ITENS_GERADOS];
static int numFiltro = 0;
static int filtroVersao = 0;        /* sobe a cada rebuildFiltro */
static int sel = 0;                 /* posicao no filtro */
static int cat = 0;                 /* 0 = Todas */
static int qtdPorItem[NUM_ITENS_GERADOS];   /* quantidade lembrada por item */
static char resultadoTitulo[64];
static char resultadoTexto[256];

/* busca: consulta ativa (vale p/ lista), a que esta sendo digitada
 * e a anterior (p/ o B cancelar restaurando) */
static char busca[BUSCA_MAX + 1] = "";
static char buscaEdit[BUSCA_MAX + 1] = "";
static char buscaAnterior[BUSCA_MAX + 1] = "";
static int buscaCursor = 0;         /* 0..35 letras/numeros, 36..39 acoes */

/* cache de icones da pagina atual (24 texturas no maximo) */
static SpriteItem cacheIcones[POR_PAGINA];
static int cachePagina = -2;        /* pagina carregada (-1 = vazia) */
static int cacheVersao = -1;        /* filtroVersao do cache */

/* ---------- texto e desenho basico ---------- */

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

/* largura aproximada do texto (fonte proporcional do citro2d),
 * so p/ alinhar a direita e centralizar rotulos curtos */
static float larguraTexto(const char *s, float escala) {
    return (float)strlen(s ? s : "") * escala * 14.5f;
}

static void drawTextDireita(float xDireita, float y, const char *s,
                            u32 color, float escala) {
    drawTextEscala(xDireita - larguraTexto(s, escala), y, s, color, escala);
}

static void drawTextCentrado(float x, float w, float y, const char *s,
                             u32 color, float escala) {
    drawTextEscala(x + (w - larguraTexto(s, escala)) / 2.0f, y, s,
                   color, escala);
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

/* moldura (contorno) de espessura dada, sem preencher o miolo */
static void desenharMoldura(float x, float y, float w, float h,
                            float esp, u32 cor) {
    C2D_DrawRectSolid(x, y, 0, w, esp, cor);
    C2D_DrawRectSolid(x, y + h - esp, 0, w, esp, cor);
    C2D_DrawRectSolid(x, y, 0, esp, h, cor);
    C2D_DrawRectSolid(x + w - esp, y, 0, esp, h, cor);
}

static void desenharFundo(C3D_RenderTarget *alvo) {
    C2D_TargetClear(alvo, COL_BG);
    C2D_SceneBegin(alvo);
}

/* ---------- filtro: categoria + busca ---------- */

static char minuscula(char c) {
    return (c >= 'A' && c <= 'Z') ? (char)(c - 'A' + 'a') : c;
}

/* substring sem diferenciar maiusculas/minusculas (ASCII) */
static int contemCI(const char *texto, const char *trecho) {
    size_t n = strlen(trecho);
    if (n == 0) return 1;
    for (const char *p = texto; *p != '\0'; p++) {
        size_t i = 0;
        while (i < n && p[i] != '\0' &&
               minuscula(p[i]) == minuscula(trecho[i]))
            i++;
        if (i == n) return 1;
    }
    return 0;
}

static int itemPassaFiltro(int i, const char *consulta) {
    const ItemTerrariaGerado *it = &ITENS_GERADOS[i];
    if (CATEGORIAS[cat].chave != NULL &&
        strcmp(it->categoria, CATEGORIAS[cat].chave) != 0)
        return 0;
    return contemCI(it->nome, consulta) || contemCI(it->nome_en, consulta);
}

static void rebuildFiltro(void) {
    numFiltro = 0;
    for (int i = 0; i < (int)NUM_ITENS_GERADOS; i++)
        if (itemPassaFiltro(i, busca))
            filtro[numFiltro++] = i;
    if (numFiltro == 0) sel = 0;
    else {
        if (sel >= numFiltro) sel = numFiltro - 1;
        if (sel < 0) sel = 0;
    }
    filtroVersao++;
}

/* quantos itens a consulta em digitacao encontraria (tela de busca) */
static int contarBusca(const char *consulta) {
    int n = 0;
    for (int i = 0; i < (int)NUM_ITENS_GERADOS; i++)
        if (itemPassaFiltro(i, consulta)) n++;
    return n;
}

static const char *rotuloCategoriaItem(const ItemTerrariaGerado *it) {
    for (int i = 1; i < NUM_CATEGORIAS; i++)
        if (strcmp(it->categoria, CATEGORIAS[i].chave) == 0)
            return CATEGORIAS[i].rotulo;
    return it->categoria;
}

/* item selecionado, ou NULL se o filtro esta vazio */
static const ItemTerrariaGerado *itemSel(void) {
    if (numFiltro == 0) return NULL;
    return &ITENS_GERADOS[filtro[sel]];
}

static int qtdSel(void) {
    const ItemTerrariaGerado *it = itemSel();
    int q;
    if (it == NULL) return 0;
    q = qtdPorItem[filtro[sel]];
    if (q < 1) q = 1;
    if (q > it->maxStack) q = it->maxStack;
    return q;
}

static void definirQtd(int q) {
    const ItemTerrariaGerado *it = itemSel();
    if (it == NULL) return;
    if (q < 1) q = 1;
    if (q > it->maxStack) q = it->maxStack;
    qtdPorItem[filtro[sel]] = q;
}

static void trocarCategoria(int delta) {
    cat = (cat + delta + NUM_CATEGORIAS) % NUM_CATEGORIAS;
    sel = 0;
    rebuildFiltro();
}

/* move na grade sem circular: para nas pontas (clamp) */
static void moverGrade(int delta) {
    if (numFiltro == 0) return;
    sel += delta;
    if (sel < 0) sel = 0;
    if (sel >= numFiltro) sel = numFiltro - 1;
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

/* ---------- cache de icones da pagina ---------- */

static void liberarCacheIcones(void) {
    for (int i = 0; i < POR_PAGINA; i++)
        sprite_item_liberar(&cacheIcones[i]);
    cachePagina = -2;
    cacheVersao = -1;
}

/* recarrega so quando a pagina ou o filtro (categoria/busca) muda */
static void atualizarCacheIcones(void) {
    int pagina = (numFiltro == 0) ? -1 : sel / POR_PAGINA;
    if (pagina == cachePagina && filtroVersao == cacheVersao) return;
    for (int i = 0; i < POR_PAGINA; i++)
        sprite_item_liberar(&cacheIcones[i]);
    if (pagina >= 0) {
        for (int slot = 0; slot < POR_PAGINA; slot++) {
            int idx = pagina * POR_PAGINA + slot;
            if (idx >= numFiltro) break;
            sprite_item_carregar(ITENS_GERADOS[filtro[idx]].sprite,
                                 &cacheIcones[slot]);
        }
    }
    cachePagina = pagina;
    cacheVersao = filtroVersao;
}

/* icone do cache no quadrado (x,y,lado); sem PNG, placeholder
 * honesto: fundo roxo escuro + inicial do nome */
static void desenharIcone(const SpriteItem *sp,
                          const ItemTerrariaGerado *it,
                          float x, float y, float lado) {
    if (sp != NULL && sp->ok && sp->img.subtex != NULL) {
        float w = sp->img.subtex->width;
        float h = sp->img.subtex->height;
        float escala = lado / (w > h ? w : h);
        float dx = x + (lado - w * escala) / 2.0f;
        float dy = y + (lado - h * escala) / 2.0f;
        C2D_DrawImageAt(sp->img, dx, dy, 0.5f, NULL, escala, escala);
    } else {
        char inicial[2] = {it ? it->nome[0] : '?', '\0'};
        float escala = lado / 64.0f;
        C2D_DrawRectSolid(x, y, 0, lado, lado, COL_PANEL2);
        drawTextEscala(x + lado / 2.0f - escala * 7.25f,
                       y + lado / 2.0f - escala * 15.0f,
                       inicial, COL_AMARELO, escala);
        if (lado >= 96.0f && it != NULL)
            drawTextCentrado(x, lado, y + lado - 16, "sem icone",
                             COL_CINZA, 0.38f);
    }
}

/* ---------- confirmar (camada de save isolada, bloqueada) ---------- */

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
    if (it == NULL) return;
    if (it->vitrine) {
        /* nao existe no 3DS: aparece so para ver (contorno
         * vermelho), nunca e adicionado */
        snprintf(resultadoTitulo, sizeof(resultadoTitulo),
                 "Nao existe no 3DS");
        snprintf(resultadoTexto, sizeof(resultadoTexto),
                 "%s nao existe na versao 3DS.\n"
                 "Aparece so para ver, com contorno\n"
                 "vermelho, e nao pode ser adicionado.", it->nome);
        tela = TELA_RESULTADO;
        return;
    }
    /* a camada de save recusa sem escrever (formato em estudo) */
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

/* ---------- busca ---------- */

static const char TECLAS_BUSCA[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
#define NUM_TECLAS_BUSCA 36
enum { ACAO_ESPACO, ACAO_APAGAR, ACAO_LIMPAR, ACAO_OK };
static const char *ACOES_BUSCA[] = {"ESPACO", "APAGAR", "LIMPAR", "OK"};
#define NUM_ACOES_BUSCA 4
#define BUSCA_COLS 9

/* geometria do teclado (tela de baixo da busca) */
static void teclaBuscaRect(int indice, float *x, float *y,
                           float *w, float *h) {
    if (indice < NUM_TECLAS_BUSCA) {
        *x = 4.0f + (indice % BUSCA_COLS) * 35.0f;
        *y = 6.0f + (indice / BUSCA_COLS) * 38.0f;
        *w = 33.0f;
        *h = 34.0f;
    } else {
        *x = 4.0f + (indice - NUM_TECLAS_BUSCA) * 79.0f;
        *y = 162.0f;
        *w = 75.0f;
        *h = 44.0f;
    }
}

static void abrirBusca(void) {
    snprintf(buscaAnterior, sizeof(buscaAnterior), "%s", busca);
    snprintf(buscaEdit, sizeof(buscaEdit), "%s", busca);
    buscaCursor = 0;
    tela = TELA_BUSCA;
}

static void aplicarBusca(void) {
    snprintf(busca, sizeof(busca), "%s", buscaEdit);
    sel = 0;
    rebuildFiltro();
    tela = TELA_LISTA;
}

static void cancelarBusca(void) {
    /* restaura a consulta anterior; a ativa nunca mudou */
    snprintf(buscaEdit, sizeof(buscaEdit), "%s", buscaAnterior);
    tela = TELA_LISTA;
}

static void buscaApagar(void) {
    size_t n = strlen(buscaEdit);
    if (n > 0) buscaEdit[n - 1] = '\0';
}

static void buscaAcrescentar(char c) {
    size_t n = strlen(buscaEdit);
    if (n >= BUSCA_MAX) return;
    if (c == ' ' && (n == 0 || buscaEdit[n - 1] == ' ')) return;
    buscaEdit[n] = c;
    buscaEdit[n + 1] = '\0';
}

static void ativarTeclaBusca(int indice) {
    if (indice < NUM_TECLAS_BUSCA) {
        buscaAcrescentar(TECLAS_BUSCA[indice]);
    } else if (indice - NUM_TECLAS_BUSCA == ACAO_ESPACO) {
        buscaAcrescentar(' ');
    } else if (indice - NUM_TECLAS_BUSCA == ACAO_APAGAR) {
        buscaApagar();
    } else if (indice - NUM_TECLAS_BUSCA == ACAO_LIMPAR) {
        buscaEdit[0] = '\0';
    } else {
        aplicarBusca();
    }
}

/* cursor do teclado: linhas de 9 teclas + linha de 4 acoes */
static void moverCursorBusca(int dx, int dy) {
    int lin, col, cols;
    if (buscaCursor < NUM_TECLAS_BUSCA) {
        lin = buscaCursor / BUSCA_COLS;
        col = buscaCursor % BUSCA_COLS;
    } else {
        lin = 4;
        col = buscaCursor - NUM_TECLAS_BUSCA;
    }
    lin += dy;
    if (lin < 0) lin = 0;
    if (lin > 4) lin = 4;
    cols = (lin < 4) ? BUSCA_COLS : NUM_ACOES_BUSCA;
    col += dx;
    if (col < 0) col = 0;
    if (col >= cols) col = cols - 1;
    buscaCursor = (lin < 4) ? lin * BUSCA_COLS + col
                            : NUM_TECLAS_BUSCA + col;
}

/* ---------- telas de cima (400x240) ---------- */

/* cabecalho y0..34: titulo amarelo + chip da categoria a direita */
static void desenharCabecalhoTopo(const char *titulo) {
    C2D_DrawRectSolid(0, 0, 0, 400, 34, COL_PANEL);
    C2D_DrawRectSolid(0, 32, 0, 400, 2, COL_ROXO);
    drawTextEscala(14, 8, titulo, COL_AMARELO, 0.62f);
    C2D_DrawRectSolid(262, 6, 0, 124, 22, COL_PANEL2);
    desenharMoldura(262, 6, 124, 22, 1, COL_ROXO);
    drawTextCentrado(262, 124, 9, CATEGORIAS[cat].rotulo,
                     COL_ROXO_CLARO, 0.48f);
}

/* rodape y210..240: aviso de bloqueio + autor */
static void desenharRodapeTopo(void) {
    C2D_DrawRectSolid(0, 210, 0, 400, 30, COL_PANEL);
    C2D_DrawRectSolid(0, 210, 0, 400, 2, COL_ROXO);
    drawTextEscala(14, 212, "Escrita em save: BLOQUEADA (formato em estudo)",
                   COL_VERMELHO, 0.45f);
    drawTextDireita(386, 226, "por DarknessMetal7", COL_CINZA, 0.4f);
}

/* painel do item selecionado (lista e confirmacao):
 * icone 96x96 no painel 132x132 em x14 y46, dados a direita x162 */
static void desenharPainelItemTopo(int confirmando) {
    const ItemTerrariaGerado *it = itemSel();
    char linha[160];
    float escalaNome;

    desenharCabecalhoTopo(confirmando ? "Confirmar item"
                                      : "Terraria Editor 3DS");

    /* painel do icone: moldura roxa 2px, vermelha 3px se o item
     * nao existe no 3DS (so o contorno muda, sem rotulo) */
    if (it != NULL && it->vitrine) {
        C2D_DrawRectSolid(14, 46, 0, 132, 132, COL_VERMELHO);
        C2D_DrawRectSolid(17, 49, 0, 126, 126, COL_CELULA);
    } else {
        C2D_DrawRectSolid(14, 46, 0, 132, 132, COL_ROXO);
        C2D_DrawRectSolid(16, 48, 0, 128, 128, COL_CELULA);
    }

    if (it == NULL) {
        desenharIcone(NULL, NULL, 32, 64, 96);
        drawTextEscala(162, 52, "Nenhum item encontrado",
                       COL_BRANCO, 0.5f);
        drawTextEscala(162, 86, "Tente outra busca ou categoria.",
                       COL_CINZA, 0.45f);
        drawTextEscala(162, 156, "Y: buscar   L/R: categoria",
                       COL_CINZA, 0.42f);
        desenharRodapeTopo();
        return;
    }

    /* icone grande reusa o slot do cache da pagina */
    desenharIcone(&cacheIcones[sel % POR_PAGINA], it, 32, 64, 96);

    escalaNome = 0.62f;
    if (strlen(it->nome) > 32) escalaNome = 0.42f;
    else if (strlen(it->nome) > 24) escalaNome = 0.5f;
    drawTextEscala(162, 52, it->nome, COL_BRANCO, escalaNome);
    snprintf(linha, sizeof(linha), "Categoria: %s",
             rotuloCategoriaItem(it));
    drawText(162, 86, linha, COL_CINZA);

    if (confirmando) {
        snprintf(linha, sizeof(linha), "Quantidade: %d", qtdSel());
        drawTextEscala(162, 106, linha, COL_CIANO, 0.68f);
        snprintf(linha, sizeof(linha), "maximo %d por slot",
                 it->maxStack);
        drawTextEscala(162, 140, linha, COL_CINZA, 0.45f);
    } else {
        snprintf(linha, sizeof(linha), "Quantidade: %d / max %d por slot",
                 qtdSel(), it->maxStack);
        drawTextEscala(162, 110, linha, COL_CIANO, 0.45f);
    }

    /* barra da quantidade em relacao ao maximo do slot: 210x10 */
    C2D_DrawRectSolid(162, confirmando ? 162 : 132, 0, 210, 10,
                      COL_PANEL2);
    if (it->maxStack > 0)
        C2D_DrawRectSolid(162, confirmando ? 162 : 132, 0,
                          210.0f * (float)qtdSel() / (float)it->maxStack,
                          10, COL_VERDE);

    if (confirmando) {
        /* aviso vermelho no rodape */
        C2D_DrawRectSolid(0, 210, 0, 400, 30, COL_PANEL);
        C2D_DrawRectSolid(0, 210, 0, 400, 2, COL_ROXO);
        drawTextEscala(14, 212,
                       "Aviso: a escrita esta bloqueada nesta versao;",
                       COL_VERMELHO, 0.42f);
        drawTextEscala(14, 226, "confirmar so mostra o motivo.",
                       COL_VERMELHO, 0.42f);
        drawTextDireita(386, 226, "por DarknessMetal7", COL_CINZA, 0.4f);
    } else {
        drawTextEscala(162, 156, "A: abrir item   Y: buscar",
                       COL_CINZA, 0.42f);
        drawTextEscala(162, 176, "L/R: categoria   SELECT: diagnostico",
                       COL_CINZA, 0.42f);
        desenharRodapeTopo();
    }
}

static void desenharTopoBusca(void) {
    char linha[160];
    desenharCabecalhoTopo("Buscar item");

    /* consulta em digitacao */
    C2D_DrawRectSolid(14, 52, 0, 372, 56, COL_PANEL);
    desenharMoldura(14, 52, 372, 56, 2, COL_ROXO);
    if (buscaEdit[0] == '\0') {
        drawTextEscala(28, 66, "Digite para buscar...", COL_CINZA, 0.6f);
    } else {
        snprintf(linha, sizeof(linha), "%s_", buscaEdit);
        drawTextEscala(28, 66, linha, COL_BRANCO, 0.7f);
    }

    {
        int encontrados = contarBusca(buscaEdit);
        snprintf(linha, sizeof(linha), "%d %s encontrados", encontrados,
                 encontrados == 1 ? "item" : "itens");
    }
    drawTextEscala(14, 124, linha, COL_CIANO, 0.55f);
    drawTextEscala(14, 156, "Toque nas letras ou use D-pad + A",
                   COL_CINZA, 0.45f);
    drawTextEscala(14, 176, "X: apagar   B: cancelar   OK: aplicar",
                   COL_CINZA, 0.45f);
    desenharRodapeTopo();
}

static void desenharTopoDiagnostico(void) {
    const SaveDiagnostico *d = save_diagnostico();
    char linha[192];
    desenharCabecalhoTopo("Diagnostico do save");
    C2D_DrawRectSolid(14, 46, 0, 372, 156, COL_PANEL);
    desenharMoldura(14, 46, 372, 156, 2, COL_ROXO);
    snprintf(linha, sizeof(linha), "Estado: %s",
             save_estado_texto(d->estado));
    drawText(28, 60, linha, COL_BRANCO);
    snprintf(linha, sizeof(linha), "Formato confirmado: %s",
             d->formato_confirmado ? "sim" : "NAO (em estudo)");
    drawText(28, 82, linha, COL_BRANCO);
    snprintf(linha, sizeof(linha), "Escrita habilitada: %s",
             d->escrita_habilitada ? "sim" : "NAO - bloqueada");
    drawText(28, 104, linha,
             d->escrita_habilitada ? COL_VERDE : COL_VERMELHO);
    snprintf(linha, sizeof(linha), "Sprites embutidos: %d PNG(s)%s",
             d->sprites_embutidos,
             d->romfs_ok ? "" : " (romfs nao acessivel)");
    drawText(28, 126, linha, COL_BRANCO);
    drawTextLinhas(28, 148, d->mensagem, COL_CINZA, 16);
    drawTextEscala(28, 184, "Nenhum arquivo do jogo e lido ou escrito.",
                   COL_CINZA, 0.45f);
    desenharRodapeTopo();
}

static void desenharTopoResultado(void) {
    desenharCabecalhoTopo(resultadoTitulo);
    C2D_DrawRectSolid(14, 46, 0, 372, 150, COL_PANEL);
    desenharMoldura(14, 46, 372, 150, 2, COL_ROXO);
    drawTextLinhas(28, 70, resultadoTexto, COL_BRANCO, 20);
    drawText(28, 166, "Seu personagem nao foi alterado.", COL_VERDE);
    desenharRodapeTopo();
}

/* ---------- telas de baixo (320x240) ---------- */

static void desenharBaixoLista(void) {
    char linha[160];
    int pagina = (numFiltro == 0) ? 0 : sel / POR_PAGINA;
    int totalPaginas = (numFiltro + POR_PAGINA - 1) / POR_PAGINA;
    const ItemTerrariaGerado *it = itemSel();

    /* cabecalho y0..26: categoria (+ busca ativa) e contagem */
    C2D_DrawRectSolid(0, 0, 0, 320, 26, COL_PANEL);
    C2D_DrawRectSolid(0, 24, 0, 320, 2, COL_ROXO);
    if (busca[0] != '\0')
        snprintf(linha, sizeof(linha), "< %s > \"%s\"",
                 CATEGORIAS[cat].rotulo, busca);
    else
        snprintf(linha, sizeof(linha), "< %s >", CATEGORIAS[cat].rotulo);
    if (strlen(linha) > 22) { /* nao invadir a contagem da direita */
        linha[19] = '.';
        linha[20] = '.';
        linha[21] = '.';
        linha[22] = '\0';
    }
    drawText(8, 5, linha, COL_AMARELO);
    snprintf(linha, sizeof(linha), "%d %s  pag %d/%d", numFiltro,
             numFiltro == 1 ? "item" : "itens",
             numFiltro == 0 ? 0 : pagina + 1, totalPaginas);
    drawTextDireita(312, 6, linha, COL_CINZA, 0.45f);

    /* grade 6x4: fundo + icone 36x36 centrado */
    for (int slot = 0; slot < POR_PAGINA; slot++) {
        int idx = pagina * POR_PAGINA + slot;
        float x = CELULA_X(slot % GRADE_COLS);
        float y = CELULA_Y(slot / GRADE_COLS);
        if (idx >= numFiltro) break;
        C2D_DrawRectSolid(x, y, 0, CELULA_W, CELULA_H,
                          idx == sel ? COL_CELULA_SEL : COL_CELULA);
        desenharIcone(&cacheIcones[slot],
                      &ITENS_GERADOS[filtro[idx]],
                      x + 7, y + 3, 36);
    }
    /* contornos por cima: vermelho p/ item que nao existe no 3DS,
     * ciano+amarelo p/ selecionado (vermelho por fora se os dois) */
    for (int slot = 0; slot < POR_PAGINA; slot++) {
        int idx = pagina * POR_PAGINA + slot;
        float x = CELULA_X(slot % GRADE_COLS);
        float y = CELULA_Y(slot / GRADE_COLS);
        const ItemTerrariaGerado *li;
        if (idx >= numFiltro) break;
        li = &ITENS_GERADOS[filtro[idx]];
        if (li->vitrine && idx == sel)
            desenharMoldura(x - 2, y - 2, CELULA_W + 4, CELULA_H + 4,
                            2, COL_VERMELHO);
        else if (li->vitrine)
            desenharMoldura(x, y, CELULA_W, CELULA_H, 2, COL_VERMELHO);
        if (idx == sel) {
            desenharMoldura(x, y, CELULA_W, CELULA_H, 2, COL_CIANO);
            desenharMoldura(x + 2, y + 2, CELULA_W - 4, CELULA_H - 4,
                            1, COL_AMARELO);
        }
    }

    /* rodape y208..240: nome do selecionado + ajuda */
    C2D_DrawRectSolid(0, 208, 0, 320, 32, COL_PANEL);
    C2D_DrawRectSolid(0, 208, 0, 320, 2, COL_ROXO);
    if (it != NULL) {
        drawText(8, 210, it->nome, COL_BRANCO);
        drawTextEscala(8, 225, "Toque seleciona, toque de novo abre",
                       COL_CINZA, 0.42f);
    } else {
        drawText(8, 210, "Nenhum item encontrado", COL_BRANCO);
        drawTextEscala(8, 225, "Y: buscar   L/R: categoria",
                       COL_CINZA, 0.42f);
    }
}

static void desenharBaixoBusca(void) {
    for (int i = 0; i < NUM_TECLAS_BUSCA + NUM_ACOES_BUSCA; i++) {
        float x, y, w, h;
        u32 fundo = COL_BOTAO, texto = COL_BRANCO;
        char rotulo[8];
        teclaBuscaRect(i, &x, &y, &w, &h);
        if (i < NUM_TECLAS_BUSCA) {
            rotulo[0] = TECLAS_BUSCA[i];
            rotulo[1] = '\0';
        } else {
            snprintf(rotulo, sizeof(rotulo), "%s",
                     ACOES_BUSCA[i - NUM_TECLAS_BUSCA]);
            if (i - NUM_TECLAS_BUSCA == ACAO_OK) {
                fundo = COL_VERDE;
                texto = COL_BG;
            } else if (i - NUM_TECLAS_BUSCA != ACAO_ESPACO) {
                fundo = COL_PANEL2;
            }
        }
        if (i == buscaCursor) fundo = COL_CELULA_SEL;
        C2D_DrawRectSolid(x, y, 0, w, h, fundo);
        desenharMoldura(x, y, w, h, 1, COL_ROXO);
        if (i == buscaCursor) {
            desenharMoldura(x, y, w, h, 2, COL_CIANO);
            desenharMoldura(x + 2, y + 2, w - 4, h - 4, 1, COL_AMARELO);
        }
        drawTextCentrado(x, w, y + (i < NUM_TECLAS_BUSCA ? 8 : 13),
                         rotulo, texto,
                         i < NUM_TECLAS_BUSCA ? 0.55f : 0.5f);
    }
    drawTextEscala(8, 216, "X: apagar   B: cancelar   START: sair",
                   COL_CINZA, 0.42f);
}

static void desenharBaixoConfirmar(void) {
    const ItemTerrariaGerado *it = itemSel();
    char linha[96];
    C2D_DrawRectSolid(0, 0, 0, 320, 62, COL_PANEL);
    C2D_DrawRectSolid(0, 60, 0, 320, 2, COL_ROXO);
    if (it != NULL) {
        snprintf(linha, sizeof(linha), "%s  x%d", it->nome, qtdSel());
        drawText(16, 10, linha, COL_BRANCO);
    }
    drawText(16, 32, "Ajuste a quantidade e confirme:", COL_CINZA);
    for (int i = 0; i < NUM_BOTOES; i++) {
        const Botao *b = &BOTOES[i];
        u32 fundo = (b->acao == BTN_CONFIRMAR) ? COL_VERDE : COL_BOTAO;
        u32 texto = (b->acao == BTN_CONFIRMAR) ? COL_BG : COL_BRANCO;
        if (b->acao == BTN_VOLTAR) fundo = COL_PANEL2;
        C2D_DrawRectSolid(b->x, b->y, 0, b->w, b->h, fundo);
        desenharMoldura(b->x, b->y, b->w, b->h, 2,
                        b->acao == BTN_CONFIRMAR ? COL_VERDE : COL_ROXO);
        drawTextCentrado(b->x, b->w, b->y + 13, b->rotulo, texto, 0.55f);
    }
    drawTextEscala(16, 192, "Esq/Dir: -1/+1   Baixo/Cima: -10/+10",
                   COL_CINZA, 0.42f);
    drawTextEscala(16, 210, "Y: maximo   X: voltar p/ 1   B: voltar",
                   COL_CINZA, 0.42f);
}

static void desenharBaixoVoltar(void) {
    C2D_DrawRectSolid(60, 96, 0, 200, 48, COL_BOTAO);
    desenharMoldura(60, 96, 200, 48, 2, COL_ROXO);
    drawTextCentrado(60, 200, 112, "Voltar (B ou A)", COL_BRANCO, 0.55f);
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

    romfsInit();
    save_init(); /* diagnostico somente-leitura; nao escreve nada */
    rebuildFiltro();

    while (aptMainLoop()) {
        hidScanInput();
        u32 kDown = hidKeysDown();
        u32 kHeld = hidKeysHeld();
        touchPosition tp = {0, 0};
        if (kDown & KEY_TOUCH) hidTouchRead(&tp);
        if (kDown & KEY_START) break;

        if (kHeld & (KEY_DUP | KEY_DDOWN | KEY_DLEFT | KEY_DRIGHT |
                     KEY_CPAD_UP | KEY_CPAD_DOWN |
                     KEY_CPAD_LEFT | KEY_CPAD_RIGHT))
            repetirFrames++;
        else
            repetirFrames = 0;

        if (tela == TELA_LISTA) {
            if (acionou(kDown, kHeld, KEY_DLEFT | KEY_CPAD_LEFT))
                moverGrade(-1);
            if (acionou(kDown, kHeld, KEY_DRIGHT | KEY_CPAD_RIGHT))
                moverGrade(1);
            if (acionou(kDown, kHeld, KEY_DUP | KEY_CPAD_UP))
                moverGrade(-GRADE_COLS);
            if (acionou(kDown, kHeld, KEY_DDOWN | KEY_CPAD_DOWN))
                moverGrade(GRADE_COLS);
            if (kDown & KEY_L) trocarCategoria(-1);
            if (kDown & KEY_R) trocarCategoria(1);
            if ((kDown & KEY_A) && numFiltro > 0) tela = TELA_CONFIRMAR;
            if (kDown & KEY_Y) abrirBusca();
            if (kDown & KEY_SELECT) {
                save_reexecutar_diagnostico();
                tela = TELA_DIAGNOSTICO;
            }
            if (kDown & KEY_TOUCH) {
                if (tp.py < 26) { /* cabecalho: tercos trocam categoria */
                    if (tp.px < 107) trocarCategoria(-1);
                    else if (tp.px >= 213) trocarCategoria(1);
                } else if (tp.px >= 4 && tp.py >= 30) {
                    int col = (tp.px - 4) / 52;
                    int lin = (tp.py - 30) / 44;
                    if (col < GRADE_COLS && lin < GRADE_LINHAS &&
                        (tp.px - 4) % 52 < 50 && (tp.py - 30) % 44 < 42) {
                        int idx = (sel / POR_PAGINA) * POR_PAGINA +
                                  lin * GRADE_COLS + col;
                        if (idx < numFiltro) {
                            if (idx == sel) tela = TELA_CONFIRMAR;
                            else sel = idx;
                        }
                    }
                }
            }
        } else if (tela == TELA_BUSCA) {
            if (acionou(kDown, kHeld, KEY_DLEFT | KEY_CPAD_LEFT))
                moverCursorBusca(-1, 0);
            if (acionou(kDown, kHeld, KEY_DRIGHT | KEY_CPAD_RIGHT))
                moverCursorBusca(1, 0);
            if (acionou(kDown, kHeld, KEY_DUP | KEY_CPAD_UP))
                moverCursorBusca(0, -1);
            if (acionou(kDown, kHeld, KEY_DDOWN | KEY_CPAD_DOWN))
                moverCursorBusca(0, 1);
            if (kDown & KEY_A) ativarTeclaBusca(buscaCursor);
            if (kDown & KEY_X) buscaApagar();
            if (kDown & KEY_B) cancelarBusca();
            if (kDown & KEY_TOUCH) {
                for (int i = 0;
                     i < NUM_TECLAS_BUSCA + NUM_ACOES_BUSCA; i++) {
                    float x, y, w, h;
                    teclaBuscaRect(i, &x, &y, &w, &h);
                    if (tocouEm(tp, x, y, w, h)) {
                        buscaCursor = i;
                        ativarTeclaBusca(i);
                        break;
                    }
                }
            }
        } else if (tela == TELA_CONFIRMAR) {
            const ItemTerrariaGerado *it = itemSel();
            if (it != NULL) {
                if (acionou(kDown, kHeld, KEY_DLEFT))
                    definirQtd(qtdSel() - 1);
                if (acionou(kDown, kHeld, KEY_DRIGHT))
                    definirQtd(qtdSel() + 1);
                if (acionou(kDown, kHeld, KEY_DDOWN))
                    definirQtd(qtdSel() - 10);
                if (acionou(kDown, kHeld, KEY_DUP))
                    definirQtd(qtdSel() + 10);
                if (kDown & KEY_Y) definirQtd(it->maxStack);
                if (kDown & KEY_X) definirQtd(1);
                if (kDown & KEY_B) tela = TELA_LISTA;
                if (kDown & KEY_A) confirmar();
                if (kDown & KEY_TOUCH) {
                    for (int i = 0; i < NUM_BOTOES; i++) {
                        const Botao *b = &BOTOES[i];
                        if (!tocouEm(tp, b->x, b->y, b->w, b->h))
                            continue;
                        if (b->acao == BTN_MENOS)
                            definirQtd(qtdSel() - 1);
                        else if (b->acao == BTN_MAIS)
                            definirQtd(qtdSel() + 1);
                        else if (b->acao == BTN_MAX)
                            definirQtd(it->maxStack);
                        else if (b->acao == BTN_VOLTAR)
                            tela = TELA_LISTA;
                        else if (b->acao == BTN_CONFIRMAR)
                            confirmar();
                        break;
                    }
                }
            } else {
                tela = TELA_LISTA; /* filtro vazio nao confirma nada */
            }
        } else { /* diagnostico / resultado */
            if (kDown & (KEY_B | KEY_A)) tela = TELA_LISTA;
        }

        atualizarCacheIcones();

        C3D_FrameBegin(0);
        desenharFundo(top);
        if (tela == TELA_LISTA) desenharPainelItemTopo(0);
        else if (tela == TELA_CONFIRMAR) desenharPainelItemTopo(1);
        else if (tela == TELA_BUSCA) desenharTopoBusca();
        else if (tela == TELA_DIAGNOSTICO) desenharTopoDiagnostico();
        else desenharTopoResultado();

        desenharFundo(bot);
        if (tela == TELA_LISTA) desenharBaixoLista();
        else if (tela == TELA_BUSCA) desenharBaixoBusca();
        else if (tela == TELA_CONFIRMAR) desenharBaixoConfirmar();
        else desenharBaixoVoltar();
        C3D_FrameEnd(0);
    }

    liberarCacheIcones();
    if (textBuf != NULL) C2D_TextBufDelete(textBuf);
    romfsExit();
    C2D_Fini();
    C3D_Fini();
    gfxExit();
    return 0;
}
