/* Terraria Editor 3DS — camada de save ISOLADA (somente leitura)
 * por DarknessMetal7.
 *
 * ESTADO ATUAL (honesto): o formato do save do Terraria 3DS ainda
 * NAO foi confirmado (ver docs/formato-save.md quando existir e o
 * README). Por isso esta camada:
 *   - NAO abre o save do jogo;
 *   - NAO escreve em nenhum arquivo (nem no SD, nem em extdata);
 *   - recusa qualquer pedido de adicionar item com um codigo claro
 *     (SAVE_BLOQUEADO_FORMATO), sem tocar em nada.
 *
 * DESCOBERTA DO EXTDATA (quando o formato for confirmado):
 * o libctru abre extdata via FSUSER_OpenArchive(ARCHIVE_EXTDATA, ...)
 * com um caminho que carrega o ID do extdata, derivado do Title ID
 * do jogo. O Title ID do Terraria 3DS (todas as regioes) ainda NAO
 * foi confirmado em fonte confiavel neste projeto, entao NENHUM
 * Title ID e chutado aqui. Quando houver confirmacao (documentacao
 * + save real despejado via Checkpoint), a abertura entra NESTE
 * modulo, e so nele — a UI nunca acessa arquivo de save direto.
 *
 * PIPELINE FUTURO DE ESCRITA (so apos formato confirmado e testado
 * em save descartavel), nesta ordem, sem pular etapa:
 *   1. localizar e abrir o save; validar assinatura/versao/tamanho
 *      — formato desconhecido = recusar SEM escrever;
 *   2. backup do arquivo original antes de qualquer escrita;
 *   3. montar a nova imagem em memoria e validar (quantidades
 *      dentro do maximo do slot, IDs legitimos do jogo);
 *   4. escrita atomica quando possivel (arquivo temporario +
 *      renomear) — nunca escrever fora do save;
 *   5. reler e verificar (checksum/estrutura) o que foi escrito;
 *   6. qualquer falha = restaurar o backup e avisar na tela.
 * A maquina de estados abaixo ja reserva os estados desse pipeline;
 * hoje so os estados de diagnostico/somente-leitura sao alcancaveis.
 */
#pragma once

typedef enum {
    SAVE_ESTADO_NAO_VERIFICADO = 0, /* antes do primeiro diagnostico */
    SAVE_ESTADO_SOMENTE_LEITURA,    /* diagnostico ok, escrita bloqueada */
    SAVE_ESTADO_FORMATO_DESCONHECIDO,
    SAVE_ESTADO_PRONTO_PARA_ESCRITA, /* futuro: formato confirmado+validado */
    SAVE_ESTADO_BACKUP,              /* futuro */
    SAVE_ESTADO_ESCREVENDO,          /* futuro */
    SAVE_ESTADO_VERIFICANDO,         /* futuro */
    SAVE_ESTADO_RESTAURANDO,         /* futuro: falha -> volta o backup */
    SAVE_ESTADO_CONCLUIDO,           /* futuro */
    SAVE_ESTADO_ERRO
} SaveEstado;

typedef enum {
    SAVE_OK = 0,
    SAVE_BLOQUEADO_FORMATO,    /* formato nao confirmado: nada foi escrito */
    SAVE_BLOQUEADO_QUANTIDADE, /* qtd fora de 1..maxStack: nada foi escrito */
    SAVE_ERRO_INTERNO
} SaveResultado;

typedef struct {
    SaveEstado estado;
    int formato_confirmado;  /* 0 ate o estudo de formato concluir */
    int escrita_habilitada;  /* 0 enquanto formato_confirmado == 0 */
    int romfs_ok;            /* romfs:/sprites acessivel (somente leitura) */
    int sprites_embutidos;   /* quantos .png ha em romfs:/sprites */
    char mensagem[192];      /* ultima mensagem p/ mostrar na tela (pt-BR) */
} SaveDiagnostico;

/* Inicializa a camada e roda o diagnostico somente-leitura.
 * Chamar depois de romfsInit(). Nao escreve em arquivo nenhum. */
void save_init(void);

/* Reexecuta o diagnostico somente-leitura (ex.: ao abrir a tela de
 * diagnostico). Nao escreve em arquivo nenhum. */
void save_reexecutar_diagnostico(void);

/* Diagnostico atual (ponteiro interno, nao liberar). */
const SaveDiagnostico *save_diagnostico(void);

/* Texto curto do estado, em pt-BR (ASCII, p/ a fonte do citro2d). */
const char *save_estado_texto(SaveEstado estado);

/* Pede para adicionar `qtd` x item (maximo do slot = maxStack).
 * HOJE sempre retorna SAVE_BLOQUEADO_* sem escrever nada, porque o
 * formato nao esta confirmado. A validacao de quantidade roda antes
 * de qualquer outra coisa, como rodara no pipeline futuro. */
SaveResultado save_solicitar_adicionar(const char *nome_item, int qtd,
                                       int max_stack);
