/* Terraria Editor 3DS — camada de save ISOLADA (somente leitura)
 * por DarknessMetal7. Ver save.h para o desenho completo.
 *
 * REGRA DE OURO DESTE ARQUIVO: enquanto o formato do save nao estiver
 * confirmado, aqui NAO existe nenhuma abertura de arquivo para
 * escrita — nem fopen("w"), nem FSUSER de escrita, nem extdata.
 * O unico acesso a arquivo e LEITURA do diretorio romfs:/sprites
 * (diagnostico de sprites embutidos). */
#include "save.h"

#include <dirent.h>
#include <stdio.h>
#include <string.h>

static SaveDiagnostico diag;

static int termina_com_png(const char *nome) {
    size_t n = strlen(nome);
    if (n < 4) return 0;
    const char *ext = nome + n - 4;
    return ext[0] == '.' &&
           (ext[1] == 'p' || ext[1] == 'P') &&
           (ext[2] == 'n' || ext[2] == 'N') &&
           (ext[3] == 'g' || ext[3] == 'G');
}

void save_reexecutar_diagnostico(void) {
    DIR *d;
    struct dirent *e;

    diag.formato_confirmado = 0;
    diag.escrita_habilitada = 0;
    diag.sprites_embutidos = 0;

    d = opendir("romfs:/sprites");
    diag.romfs_ok = (d != NULL);
    if (d != NULL) {
        while ((e = readdir(d)) != NULL) {
            if (termina_com_png(e->d_name)) diag.sprites_embutidos++;
        }
        closedir(d);
    }

    /* Sem formato confirmado, o estado honesto e somente-leitura:
     * o app navega e diagnostica, mas nao le nem escreve o save. */
    diag.estado = SAVE_ESTADO_SOMENTE_LEITURA;
    snprintf(diag.mensagem, sizeof(diag.mensagem),
             "Formato do save ainda nao confirmado.\n"
             "Escrita bloqueada: nada e alterado.");
}

void save_init(void) {
    memset(&diag, 0, sizeof(diag));
    diag.estado = SAVE_ESTADO_NAO_VERIFICADO;
    save_reexecutar_diagnostico();
}

const SaveDiagnostico *save_diagnostico(void) {
    return &diag;
}

const char *save_estado_texto(SaveEstado estado) {
    switch (estado) {
        case SAVE_ESTADO_NAO_VERIFICADO:      return "Nao verificado";
        case SAVE_ESTADO_SOMENTE_LEITURA:     return "Somente leitura (diagnostico)";
        case SAVE_ESTADO_FORMATO_DESCONHECIDO:return "Formato desconhecido - recusado";
        case SAVE_ESTADO_PRONTO_PARA_ESCRITA: return "Pronto para escrever";
        case SAVE_ESTADO_BACKUP:              return "Fazendo backup...";
        case SAVE_ESTADO_ESCREVENDO:          return "Escrevendo...";
        case SAVE_ESTADO_VERIFICANDO:         return "Verificando...";
        case SAVE_ESTADO_RESTAURANDO:         return "Restaurando backup...";
        case SAVE_ESTADO_CONCLUIDO:           return "Concluido";
        case SAVE_ESTADO_ERRO:                return "Erro";
    }
    return "Desconhecido";
}

SaveResultado save_solicitar_adicionar(const char *nome_item, int qtd,
                                       int max_stack) {
    /* 1) Validacao que vale hoje e valera no pipeline futuro:
     *    quantidade sempre dentro do que o jogo aceita num slot. */
    if (nome_item == NULL || max_stack < 1 || qtd < 1 || qtd > max_stack) {
        diag.estado = SAVE_ESTADO_SOMENTE_LEITURA;
        snprintf(diag.mensagem, sizeof(diag.mensagem),
                 "Quantidade invalida (min 1, max %d).\nNada foi escrito.",
                 max_stack);
        return SAVE_BLOQUEADO_QUANTIDADE;
    }

    /* 2) PORTAO DE SEGURANCA: sem formato confirmado e validado em
     *    save descartavel, a escrita NAO acontece. Nenhum arquivo e
     *    aberto, nenhum byte e alterado. Quando o formato for
     *    confirmado, o pipeline (backup -> escrita atomica ->
     *    releitura/verificacao -> restauracao em falha, ver save.h)
     *    entra DEPOIS deste portao, nunca antes. */
    if (!diag.formato_confirmado || !diag.escrita_habilitada) {
        diag.estado = SAVE_ESTADO_SOMENTE_LEITURA;
        snprintf(diag.mensagem, sizeof(diag.mensagem),
                 "Escrita bloqueada nesta versao.\n"
                 "O formato do save do Terraria 3DS\n"
                 "ainda nao foi confirmado.\n"
                 "Nada foi escrito.");
        return SAVE_BLOQUEADO_FORMATO;
    }

    /* Inalcancavel hoje (formato_confirmado e sempre 0). Se um dia
     * este ponto for alcancado sem o pipeline implementado, o
     * comportamento seguro continua sendo nao escrever. */
    diag.estado = SAVE_ESTADO_ERRO;
    snprintf(diag.mensagem, sizeof(diag.mensagem),
             "Pipeline de escrita nao implementado.\nNada foi escrito.");
    return SAVE_ERRO_INTERNO;
}
