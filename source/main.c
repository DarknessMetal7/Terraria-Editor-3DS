/* Terraria Editor 3DS — v0.3.2 (grade estilo PKSM, escrita BLOQUEADA)
 * por DarknessMetal7.
 *
 * Visual (Opcao A da familia, tema preto+roxo): grade de toque na
 * tela de baixo (6 colunas x 4 linhas = 24 itens por pagina, icones
 * 32x32), com fileira de botoes de categoria tocaveis (2 fileiras
 * de 4) e botao de lupa "Buscar" que abre o teclado do sistema
 * (swkbd), e o item selecionado GRANDE na tela de cima (icone
 * 96x96 num painel 132x132, nome, categoria, quantidade e barra).
 * Fundo SOLIDO preto+roxo de proposito: os fundos top/bottom do
 * atlas nao sao desenhados nesta versao, para o tema dominar e as
 * telas ficarem exatamente como o desenho aprovado.
 *
 * O que esta versao FAZ: lista de itens do Terraria 3DS em pt-BR,
 * categorias em botoes tocaveis, busca por nome (pt-BR e ingles)
 * pelo teclado do sistema do 3DS (swkbd), quantidade por item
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
 * - BGM em loop (NDSP) na tela principal, embutida no romfs
 *   (romfs:/bgm.wav, 22050 Hz mono); pausa fora dela e no teclado
 *   de busca, retoma do mesmo ponto (source/audio.c). Som do
 *   banner do HOME Menu: banner.wav na raiz, so no .cia;
 * - todos os modelos 3DS (SystemMode 64MB no RSF), sem ZL/ZR,
 *   sem C-stick e sem 3D obrigatorio;
 * - tudo em pt-BR (textos na tela em ASCII, sem depender de fonte
 *   com acentos: "Pocao" = "Poção", "Bau" = "Baú").
 *
 * Controles:
 *   Lista:      D-pad/Circle Pad move na grade (esq/dir +-1,
 *               cima/baixo +-6 sem trocar de coluna na ultima
 *               linha incompleta, segurar repete, para nas
 *               pontas sem circular) - L/R categoria - A abrir
 *               item - B limpa a busca (ou volta p/ Todos)
 *               Y ou toque na lupa "Buscar": teclado do sistema
 *               (swkbd) - SELECT diagnostico
 *               toque num botao de categoria filtra na hora;
 *               toque numa celula seleciona, toque de novo abre
 *   Busca:      teclado do sistema (swkbd), ja com a busca atual
 *               escrita; "Buscar" aplica (vazio limpa a busca),
 *               "Cancelar" mantem a busca anterior e volta
 *   Confirmar:  Esq/Dir -1/+1 - Baixo/Cima -10/+10 - Y maximo
 *               X voltar p/ 1 - A confirmar - B voltar
 *               toque nos botoes da tela de baixo tambem funciona
 *               (segurar -/+ repete, igual ao D-pad)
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
#include "audio.h"
#include "logo_som.h"
#include "logo_efeito.h" /* fade/zoom/brilho da logo */ /* riff oficial da logo Team Darkness Metal */
#include "sprites_t3x.h" /* atlas gfx/sprites.t3s (logo_team = idx 2) */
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

/* Tela de baixo (320x240), de cima p/ baixo:
 *   y2..44    botoes de categoria: 2 fileiras de 4, 76x20 cada
 *   y46..66   linha de informacao (contagem/pagina/busca ativa)
 *             + botao lupa "Buscar" a direita (84x20)
 *   y68..218  grade 6 x 4 = 24 itens por pagina, celula 50x36,
 *             icone 32x32 centrado
 *   y220..240 rodape com o nome do item selecionado */
#define GRADE_COLS 6
#define GRADE_LINHAS 4
#define POR_PAGINA (GRADE_COLS * GRADE_LINHAS)
#define CELULA_X(col) (4.0f + (col) * 52.0f)
#define CELULA_Y(lin) (68.0f + (lin) * 38.0f)
#define CELULA_W 50.0f
#define CELULA_H 36.0f
#define CAT_BTN_X(col) (4.0f + (col) * 79.0f)
#define CAT_BTN_Y(lin) (2.0f + (lin) * 22.0f)
#define CAT_BTN_W 76.0f
#define CAT_BTN_H 20.0f
#define LUPA_X 232.0f
#define LUPA_Y 46.0f
#define LUPA_W 84.0f
#define LUPA_H 20.0f

#define BUSCA_MAX 20 /* caracteres da consulta */

/* chave = categoria em itens_gerados.h; rotulo = texto do botao.
 * Ordem dos botoes (2 fileiras de 4): Todos, Armas, Vestimentas,
 * Magias e Pocoes / Ferramentas, Blocos, Materiais, Diversos.
 * "Equipamentos" aparece como Vestimentas e "Pocoes" como Magias
 * e Pocoes. Os cajados/varinhas continuam em Armas: a base nao
 * tem subtipo p/ separa-los de forma limpa (so o nome indicaria,
 * e de forma incompleta), entao o mapeamento fica simples. */
static const struct { const char *chave; const char *rotulo; } CATEGORIAS[] = {
    {NULL,           "Todos"},
    {"Armas",        "Armas"},
    {"Equipamentos", "Vestimentas"},
    {"Pocoes",       "Magias e Pocoes"},
    {"Ferramentas",  "Ferramentas"},
    {"Blocos",       "Blocos"},
    {"Material",     "Materiais"},
    {"Diversos",     "Diversos"},
};
#define NUM_CATEGORIAS ((int)(sizeof(CATEGORIAS) / sizeof(CATEGORIAS[0])))

typedef enum {
    TELA_LISTA, TELA_CONFIRMAR, TELA_DIAGNOSTICO, TELA_RESULTADO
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

/* busca: consulta ativa (vale p/ lista). Quem digita e o teclado
 * do sistema (swkbd); cancelar nao mexe nesta consulta. */
static char busca[BUSCA_MAX + 1] = "";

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

/* troca p/ a categoria dada (botao tocado ou L/R); tocar no botao
 * ja ativo nao faz nada, p/ nao perder selecao nem pagina */
static void selecionarCategoria(int nova) {
    if (nova == cat) return;
    cat = nova;
    sel = 0;
    rebuildFiltro(); /* filtroVersao sobe: cache de icones recarrega */
}

static void trocarCategoria(int delta) {
    selecionarCategoria((cat + delta + NUM_CATEGORIAS) % NUM_CATEGORIAS);
}

/* move na grade sem circular: para nas pontas (clamp).
 * Cima/baixo nao troca de coluna: na ultima linha incompleta,
 * descer de uma coluna sem item abaixo fica onde esta (antes
 * pulava para o ultimo item da lista, de outra coluna). */
static void moverGrade(int delta) {
    int novo;
    if (numFiltro == 0) return;
    novo = sel + delta;
    if (delta == GRADE_COLS || delta == -GRADE_COLS) {
        if (novo < 0 || novo >= numFiltro) return;
        sel = novo;
        return;
    }
    sel = novo;
    if (sel < 0) sel = 0;
    if (sel >= numFiltro) sel = numFiltro - 1;
}

/* B na lista: limpa a busca ativa; sem busca, volta p/ Todos */
static void limparBuscaOuCategoria(void) {
    if (busca[0] != '\0') {
        busca[0] = '\0';
        sel = 0;
        rebuildFiltro();
    } else {
        selecionarCategoria(0);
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

/* ---------- busca (teclado do sistema, swkbd) ---------- */

/* O swkbd devolve UTF-8 e os nomes da base sao ASCII sem acento:
 * tira os acentos mais comuns do portugues ("pocao" com acento
 * vira "pocao"), descarta o resto nao-ASCII, junta espacos
 * repetidos e corta as pontas. */
static void normalizarBusca(const char *origem, char *destino,
                            size_t tam) {
    size_t n = 0;
    const unsigned char *p = (const unsigned char *)origem;
    while (*p != '\0' && n + 1 < tam) {
        char c = '\0';
        if (*p < 0x80) {
            if (*p >= 0x20 && *p < 0x7F) c = (char)*p;
            p++;
        } else if (p[0] == 0xC3 && p[1] != '\0') {
            unsigned char b = p[1]; /* letras latinas com acento */
            if ((b >= 0x80 && b <= 0x85)) c = 'A';
            else if (b >= 0xA0 && b <= 0xA5) c = 'a';
            else if (b >= 0x88 && b <= 0x8B) c = 'E';
            else if (b >= 0xA8 && b <= 0xAB) c = 'e';
            else if (b >= 0x8C && b <= 0x8F) c = 'I';
            else if (b >= 0xAC && b <= 0xAF) c = 'i';
            else if (b >= 0x92 && b <= 0x96) c = 'O';
            else if (b >= 0xB2 && b <= 0xB6) c = 'o';
            else if (b >= 0x99 && b <= 0x9C) c = 'U';
            else if (b >= 0xB9 && b <= 0xBC) c = 'u';
            else if (b == 0x87) c = 'C';
            else if (b == 0xA7) c = 'c';
            else if (b == 0x91) c = 'N';
            else if (b == 0xB1) c = 'n';
            else if (b == 0x9D) c = 'Y';
            else if (b == 0xBD || b == 0xBF) c = 'y';
            p += 2;
        } else {
            p++; /* outro caractere UTF-8: ignora */
        }
        if (c == '\0') continue;
        if (c == ' ' && (n == 0 || destino[n - 1] == ' ')) continue;
        destino[n++] = c;
    }
    while (n > 0 && destino[n - 1] == ' ') n--;
    destino[n] = '\0';
}

/* Lupa (toque ou Y): abre o teclado do sistema do 3DS, ja com a
 * busca atual escrita. E bloqueante e usa as duas telas, por isso
 * e chamado fora do frame (na leitura de entrada). Confirmar
 * ("Buscar") aplica o filtro - texto vazio limpa a busca.
 * Cancelar ("Cancelar", SWKBD_BUTTON_LEFT) ou retorno especial
 * (SWKBD_BUTTON_NONE) mantem busca, categoria, selecao e pagina
 * exatamente como estavam; confirmar sem mudar o texto tambem. */
static void abrirBusca(void) {
    SwkbdState swkbd;
    char digitado[64]; /* 20 caracteres, mesmo todos com acento */
    char nova[BUSCA_MAX + 1];
    SwkbdButton botao;

    swkbdInit(&swkbd, SWKBD_TYPE_NORMAL, 2, BUSCA_MAX);
    swkbdSetHintText(&swkbd, "Buscar item: nome em portugues ou ingles");
    swkbdSetInitialText(&swkbd, busca);
    swkbdSetButton(&swkbd, SWKBD_BUTTON_LEFT, "Cancelar", false);
    swkbdSetButton(&swkbd, SWKBD_BUTTON_RIGHT, "Buscar", true);
    digitado[0] = '\0';
    audio_pausar(1); /* teclado nao e a tela principal: sem BGM */
    botao = swkbdInputText(&swkbd, digitado, sizeof(digitado));
    audio_pausar(0);
    if (botao != SWKBD_BUTTON_RIGHT) return; /* cancelou: nada muda */

    normalizarBusca(digitado, nova, sizeof(nova));
    if (strcmp(nova, busca) == 0) return; /* igual: mantem selecao */
    snprintf(busca, sizeof(busca), "%s", nova);
    sel = 0;
    rebuildFiltro(); /* filtroVersao sobe: cache de icones recarrega */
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
        drawTextEscala(162, 156, "B: limpar busca/categoria",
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
        drawTextEscala(162, 156, "A: abrir item   Y/lupa: buscar",
                       COL_CINZA, 0.42f);
        drawTextEscala(162, 176, "Categoria: botoes ou L/R",
                       COL_CINZA, 0.42f);
        drawTextEscala(162, 192, "SELECT: diagnostico  B: limpar", COL_CINZA, 0.42f);
        desenharRodapeTopo();
    }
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

/* rotulo de botao centrado, medido com a fonte de verdade:
 * encolhe so o necessario p/ caber (ex.: "Magias e Pocoes") */
static void desenharRotuloBotao(float x, float y, float w,
                                const char *rotulo, u32 cor) {
    C2D_Text t;
    float largura = 0, altura = 0, escala = 0.46f;
    if (textBuf == NULL) return;
    C2D_TextBufClear(textBuf);
    C2D_TextParse(&t, textBuf, rotulo);
    C2D_TextOptimize(&t);
    C2D_TextGetDimensions(&t, escala, escala, &largura, &altura);
    if (largura > w - 6.0f && largura > 0) {
        escala *= (w - 6.0f) / largura;
        largura = w - 6.0f;
    }
    C2D_DrawText(&t, C2D_WithColor, x + (w - largura) / 2.0f,
                 y + 4.0f + (0.46f - escala) * 15.0f, 0.5f,
                 escala, escala, cor);
}

/* lupa desenhada por codigo: circulo + cabo diagonal */
static void desenharLupa(float cx, float cy, u32 cor, u32 fundo) {
    C2D_DrawCircleSolid(cx, cy, 0.5f, 6.0f, cor);
    C2D_DrawCircleSolid(cx, cy, 0.5f, 3.5f, fundo);
    C2D_DrawLine(cx + 4.0f, cy + 4.0f, cor, cx + 8.0f, cy + 8.0f,
                 cor, 2.5f, 0.5f);
}

static void desenharBaixoLista(void) {
    char linha[160];
    int pagina = (numFiltro == 0) ? 0 : sel / POR_PAGINA;
    int totalPaginas = (numFiltro + POR_PAGINA - 1) / POR_PAGINA;
    const ItemTerrariaGerado *it = itemSel();

    /* botoes de categoria: 2 fileiras de 4, tocaveis; o ativo
     * fica roxo vivo com moldura ciano (L/R sincroniza o mesmo
     * destaque, pois os dois mexem em "cat") */
    for (int i = 0; i < NUM_CATEGORIAS; i++) {
        float x = CAT_BTN_X(i % 4);
        float y = CAT_BTN_Y(i / 4);
        int ativo = (i == cat);
        C2D_DrawRectSolid(x, y, 0, CAT_BTN_W, CAT_BTN_H,
                          ativo ? COL_ROXO : COL_BOTAO);
        desenharMoldura(x, y, CAT_BTN_W, CAT_BTN_H,
                        ativo ? 2 : 1, ativo ? COL_CIANO : COL_ROXO);
        desenharRotuloBotao(x, y, CAT_BTN_W, CATEGORIAS[i].rotulo,
                            ativo ? COL_BRANCO : COL_CINZA);
    }

    /* linha de informacao + botao lupa "Buscar" (teclado swkbd) */
    C2D_DrawRectSolid(0, 46, 0, 320, 20, COL_PANEL);
    C2D_DrawRectSolid(0, 64, 0, 320, 2, COL_ROXO);
    /* barrinha de progresso: quanto da lista ja foi rolado */
    if (totalPaginas > 0)
        C2D_DrawRectSolid(0, 64, 0,
                          320.0f * (float)(pagina + 1) /
                              (float)totalPaginas,
                          2, COL_CIANO);
    if (busca[0] != '\0')
        snprintf(linha, sizeof(linha), "\"%s\"  %d %s  pag %d/%d",
                 busca, numFiltro, numFiltro == 1 ? "item" : "itens",
                 numFiltro == 0 ? 0 : pagina + 1, totalPaginas);
    else
        snprintf(linha, sizeof(linha), "%d %s  pag %d/%d", numFiltro,
                 numFiltro == 1 ? "item" : "itens",
                 numFiltro == 0 ? 0 : pagina + 1, totalPaginas);
    if (strlen(linha) > 30) { /* nao invadir o botao da lupa */
        linha[27] = '.';
        linha[28] = '.';
        linha[29] = '.';
        linha[30] = '\0';
    }
    drawTextEscala(8, 50, linha, COL_CINZA, 0.45f);
    C2D_DrawRectSolid(LUPA_X, LUPA_Y, 0, LUPA_W, LUPA_H,
                      busca[0] != '\0' ? COL_CELULA_SEL : COL_BOTAO);
    desenharMoldura(LUPA_X, LUPA_Y, LUPA_W, LUPA_H, 2, COL_CIANO);
    desenharLupa(LUPA_X + 14, LUPA_Y + 9, COL_CIANO,
                 busca[0] != '\0' ? COL_CELULA_SEL : COL_BOTAO);
    drawTextEscala(LUPA_X + 28, LUPA_Y + 4, "Buscar", COL_BRANCO, 0.46f);

    /* grade 6x4: fundo + icone 32x32 centrado */
    for (int slot = 0; slot < POR_PAGINA; slot++) {
        int idx = pagina * POR_PAGINA + slot;
        float x = CELULA_X(slot % GRADE_COLS);
        float y = CELULA_Y(slot / GRADE_COLS);
        if (idx >= numFiltro) break;
        C2D_DrawRectSolid(x, y, 0, CELULA_W, CELULA_H,
                          idx == sel ? COL_CELULA_SEL : COL_CELULA);
        desenharIcone(&cacheIcones[slot],
                      &ITENS_GERADOS[filtro[idx]],
                      x + 9, y + 2, 32);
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

    /* rodape y220..240: nome do selecionado + ajuda curta */
    C2D_DrawRectSolid(0, 220, 0, 320, 20, COL_PANEL);
    C2D_DrawRectSolid(0, 220, 0, 320, 2, COL_ROXO);
    if (it != NULL) {
        drawTextEscala(8, 223, it->nome, COL_BRANCO, 0.46f);
        if (strlen(it->nome) <= 24)
            drawTextDireita(312, 225, "toque 2x abre", COL_CINZA, 0.4f);
    } else {
        drawTextEscala(8, 223, "Nenhum item encontrado", COL_BRANCO, 0.46f);
        drawTextDireita(312, 225, "lupa/Y: buscar", COL_CINZA, 0.4f);
    }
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

/* Logo da desenvolvedora (Team Darkness Metal, aprovada pelo
 * Guigo em 2026-12-29 p/ todos os projetos): tela de cima cheia
 * 400x240 por ~144 quadros (2,4 s, igual ao Aquela Galera), com
 * fade nas pontas; botao/toque nao pula. O logo e o indice
 * 2 do atlas (top=0, bottom=1 intactos, sem deslocar nada).
 * Falha ao carregar o atlas NAO impede o app: segue direto pra
 * grade. HOME/fechar durante o logo devolve 0 e o main cai na
 * limpeza normal, sem ligar romfs/audio/save. A folha e liberada
 * aqui mesmo, depois de sincronizar a GPU (mesma licao do crash
 * ao sair de 2026-12-22: nunca apagar textura com quadro na fila). */
static int mostrarLogoTeam(C3D_RenderTarget *top,
                           C3D_RenderTarget *bot) {
    /* Etapa 1 da intro da desenvolvedora (2026-12-30): texto
     * "Team Darkness Metal Apresenta" por 90 quadros (1,5 s),
     * fade de entrada/saida, fundo preto (sem branco), ANTES
     * da logo com o riff (etapa 2, logo abaixo). NAO pulavel:
     * botao/toque e consumido e ignorado (nao vaza pra UI);
     * so o HOME do sistema fecha: aptMainLoop falso devolve o
     * retorno de saida e o main vai pra limpeza, sem UI/BGM. */
    if (top != NULL && bot != NULL) {
        int qa;
        for (qa = 0; qa < LOGO_APRESENTA_QUADROS; qa++) {
            int alfa;
            if (!aptMainLoop()) return 0; /* HOME */
            hidScanInput();
            (void)hidKeysDown(); /* consome: nao pula */
            alfa = logo_apresenta_alfa(qa);
            C3D_FrameBegin(0);
            C2D_TargetClear(top, C2D_Color32(0, 0, 0, 255));
            C2D_SceneBegin(top);
            drawTextCentrado(0.0f, 400.0f, 96.0f, "Team Darkness Metal", COL_BRANCO, 0.70f);
            drawTextCentrado(0.0f, 400.0f, 132.0f, "Apresenta", COL_ROXO_CLARO, 0.52f);
            if (alfa > 0)
                C2D_DrawRectSolid(0.0f, 0.0f, 0.99f, 400.0f, 240.0f,
                                  C2D_Color32(0, 0, 0, (u8)alfa));
            C2D_TargetClear(bot, C2D_Color32(0, 0, 0, 255));
            C2D_SceneBegin(bot);
            C3D_FrameEnd(0);
        }
    }
    C2D_SpriteSheet folha =
        C2D_SpriteSheetLoadFromMem(sprites_t3x, sprites_t3x_size);
    if (folha == NULL) return 1; /* sem logo, app segue normal */
    C2D_Image img = C2D_SpriteSheetGetImage(folha, 2);
    if (img.subtex == NULL || img.subtex->width <= 0 ||
        img.subtex->height <= 0) {
        C2D_SpriteSheetFree(folha);
        return 1;
    }
    int continuar = 1;
    logo_som_tocar(); /* riff junto da logo, antes da UI/BGM */
    for (int quadro = 0; quadro < 144; quadro++) {
        if (!aptMainLoop()) { continuar = 0; break; } /* HOME */
        hidScanInput();
        (void)hidKeysDown(); /* nao pulavel: consome o botao */
        int alfa = logo_efeito_alfa(quadro);
        int brilho = logo_efeito_brilho(quadro);
        float escala = logo_efeito_escala(quadro);
        C3D_FrameBegin(0);
        C2D_TargetClear(top, C2D_Color32(0, 0, 0, 255));
        C2D_SceneBegin(top);
        C2D_DrawImageAt(img, (400.0f - 400.0f * escala) / 2.0f,
                        (240.0f - 240.0f * escala) / 2.0f, 0.1f, NULL,
                        400.0f * escala / img.subtex->width,
                        240.0f * escala / img.subtex->height);
        if (brilho > 0)
            C2D_DrawRectSolid(0, 0, 0.45f, 400, 240,
                              C2D_Color32(255, 255, 255, (u8)brilho));
        if (alfa > 0)
            C2D_DrawRectSolid(0, 0, 0.5f, 400, 240,
                              C2D_Color32(0, 0, 0, (u8)alfa));
        C2D_TargetClear(bot, C2D_Color32(0, 0, 0, 255));
        C2D_SceneBegin(bot);
        C3D_FrameEnd(0);
    }
    logo_som_parar(); /* HOME/fim corta o riff antes da BGM */
    C3D_FrameSync(); /* GPU parada antes de liberar a textura */
    C2D_SpriteSheetFree(folha);
    return continuar;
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

    /* Logo Team Darkness Metal antes da grade (e antes de
     * romfs/BGM: a musica so comeca na tela principal). Se o
     * HOME fechar no logo, nada do resto liga e a limpeza
     * abaixo roda com tudo desligado (audio_exit e o cache
     * vazio sao seguros assim). */
    int continuar = mostrarLogoTeam(top, bot);
    int romfsOk = 0;
    if (continuar) {
        romfsOk = (romfsInit() == 0);
        audio_init(); /* BGM em loop na tela principal (romfs:/bgm.wav) */
        save_init(); /* diagnostico somente-leitura; nao escreve nada */
        rebuildFiltro();
    }

    while (continuar && aptMainLoop()) {
        hidScanInput();
        u32 kDown = hidKeysDown();
        u32 kHeld = hidKeysHeld();
        touchPosition tp = {0, 0};
        static int toqueFrames = 0;
        static int toqueComecouConfirmar = 0;
        if (kHeld & KEY_TOUCH) {
            hidTouchRead(&tp);
            toqueFrames++;
            if ((kDown & KEY_TOUCH) && tela == TELA_CONFIRMAR)
                toqueComecouConfirmar = 1;
        } else {
            toqueFrames = 0;
            toqueComecouConfirmar = 0;
        }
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
            if (kDown & KEY_B) limparBuscaOuCategoria();
            if (kDown & KEY_Y) abrirBusca();
            if (kDown & KEY_SELECT) {
                save_reexecutar_diagnostico();
                tela = TELA_DIAGNOSTICO;
            }
            if (kDown & KEY_TOUCH) {
                if (tocouEm(tp, LUPA_X, LUPA_Y, LUPA_W, LUPA_H)) {
                    abrirBusca(); /* mesma lupa do Y: teclado swkbd */
                } else if (tp.py < 46) { /* botoes de categoria */
                    for (int i = 0; i < NUM_CATEGORIAS; i++)
                        if (tocouEm(tp, CAT_BTN_X(i % 4),
                                    CAT_BTN_Y(i / 4),
                                    CAT_BTN_W, CAT_BTN_H)) {
                            selecionarCategoria(i);
                            break;
                        }
                } else if (tp.px >= 4 && tp.py >= 68) {
                    int col = (tp.px - 4) / 52;
                    int lin = (tp.py - 68) / 38;
                    if (col < GRADE_COLS && lin < GRADE_LINHAS &&
                        (tp.px - 4) % 52 < 50 && (tp.py - 68) % 38 < 36) {
                        int idx = (sel / POR_PAGINA) * POR_PAGINA +
                                  lin * GRADE_COLS + col;
                        if (idx < numFiltro) {
                            if (idx == sel) tela = TELA_CONFIRMAR;
                            else sel = idx;
                        }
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
                if (kHeld & KEY_TOUCH) {
                    /* toque inicial aciona qualquer botao; segurar
                     * repete so -/+ (e so se o toque comecou nesta
                     * tela, p/ o dedo que abriu o item nao mexer
                     * na quantidade sem querer) */
                    int repetindo = !(kDown & KEY_TOUCH) &&
                        toqueComecouConfirmar && toqueFrames > 21 &&
                        (toqueFrames % 4) == 0;
                    if ((kDown & KEY_TOUCH) || repetindo)
                    for (int i = 0; i < NUM_BOTOES; i++) {
                        const Botao *b = &BOTOES[i];
                        if (!tocouEm(tp, b->x, b->y, b->w, b->h))
                            continue;
                        if (repetindo && b->acao != BTN_MENOS &&
                            b->acao != BTN_MAIS)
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

        /* BGM so na tela principal: pausa nas outras telas e
         * retoma do mesmo ponto ao voltar (audio.c so chama o
         * DSP quando o estado muda). */
        audio_pausar(tela != TELA_LISTA);

        atualizarCacheIcones();

        C3D_FrameBegin(0);
        desenharFundo(top);
        if (tela == TELA_LISTA) desenharPainelItemTopo(0);
        else if (tela == TELA_CONFIRMAR) desenharPainelItemTopo(1);
        else if (tela == TELA_DIAGNOSTICO) desenharTopoDiagnostico();
        else desenharTopoResultado();

        desenharFundo(bot);
        if (tela == TELA_LISTA) desenharBaixoLista();
        else if (tela == TELA_CONFIRMAR) desenharBaixoConfirmar();
        else desenharBaixoVoltar();
        C3D_FrameEnd(0);
    }

    /* Saida sem crash (2026-12-22, mesmo defeito do Editor):
     * sincronizar a GPU antes de apagar textura/target. */
    C3D_FrameSync();
    audio_exit();
    liberarCacheIcones();
    if (textBuf != NULL) C2D_TextBufDelete(textBuf);
    if (romfsOk) romfsExit();
    C2D_Fini();
    if (top != NULL) { C3D_RenderTargetDelete(top); top = NULL; }
    if (bot != NULL) { C3D_RenderTargetDelete(bot); bot = NULL; }
    C3D_Fini();
    gfxExit();
    return 0;
}
