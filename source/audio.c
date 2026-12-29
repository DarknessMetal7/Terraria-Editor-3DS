/* BGM em loop via NDSP — ver audio.h.
 *
 * <3ds.h> da libctru atual ja inclui <3ds/ndsp/ndsp.h> e
 * <3ds/ndsp/channel.h> (o antigo <3ds/ndsp.h> nao existe mais —
 * licao do build #30 do Pokemon Save Editor). O stub de checagem
 * no PC (tools/stubs/3ds.h) declara as mesmas assinaturas.
 *
 * Um unico wavebuf com looping=true: o DSP repete o PCM inteiro
 * sem corte e sem thread nossa alimentando buffers. Pausar fora da
 * tela principal e ndspChnSetPaused — retoma do mesmo ponto. */

#include <3ds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "audio.h"

#define AUDIO_CHN 0
#define AUDIO_TAXA 22050.0f
#define AUDIO_ARQUIVO "romfs:/bgm.wav"
/* Teto de sanidade: a BGM tem ~13,7 s (~590 KB). Arquivo muito
 * maior que isto nao e a nossa BGM — recusa sem tocar nada, para
 * nunca estourar a memoria linear do Old 3DS. */
#define AUDIO_MAX_BYTES (2 * 1024 * 1024)

static int g_ligado = 0;
static int g_pausado = 0;
static void *g_pcm = NULL;      /* memoria linear (DSP le daqui) */
static ndspWaveBuf g_wave;

static u32 ler_u32le(const unsigned char *p) {
    return (u32)p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) |
           ((u32)p[3] << 24);
}

static u16 ler_u16le(const unsigned char *p) {
    return (u16)((u16)p[0] | ((u16)p[1] << 8));
}

/* Le o WAV inteiro e devolve o PCM (malloc comum, o chamador copia
 * p/ a memoria linear e libera). So aceita o formato exato da BGM:
 * RIFF/WAVE, PCM (formato 1), mono, 22050 Hz, 16 bits. Qualquer
 * desvio retorna NULL — sem musica, sem erro, sem tocar no resto. */
static unsigned char *ler_wav_pcm(const char *caminho, u32 *out_bytes) {
    FILE *f = fopen(caminho, "rb");
    long tamanho;
    unsigned char *dados;
    u32 pos, pcm_inicio = 0, pcm_bytes = 0;
    int fmt_ok = 0;

    if (f == NULL) return NULL;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return NULL; }
    tamanho = ftell(f);
    if (tamanho < 44 || tamanho > AUDIO_MAX_BYTES) {
        fclose(f);
        return NULL;
    }
    if (fseek(f, 0, SEEK_SET) != 0) { fclose(f); return NULL; }
    dados = (unsigned char *)malloc((size_t)tamanho);
    if (dados == NULL) { fclose(f); return NULL; }
    if (fread(dados, 1, (size_t)tamanho, f) != (size_t)tamanho) {
        free(dados);
        fclose(f);
        return NULL;
    }
    fclose(f);

    if (memcmp(dados, "RIFF", 4) != 0 ||
        memcmp(dados + 8, "WAVE", 4) != 0) {
        free(dados);
        return NULL;
    }
    /* Percorre os chunks (fmt, data, e qualquer outro que o
     * conversor tenha inserido) em vez de assumir offset 44. */
    pos = 12;
    while (pos + 8 <= (u32)tamanho) {
        u32 chunk = ler_u32le(dados + pos + 4);
        if (pos + 8 + chunk > (u32)tamanho) break;
        if (memcmp(dados + pos, "fmt ", 4) == 0 && chunk >= 16) {
            const unsigned char *fmt = dados + pos + 8;
            fmt_ok = ler_u16le(fmt) == 1 &&        /* PCM */
                     ler_u16le(fmt + 2) == 1 &&    /* mono */
                     ler_u32le(fmt + 4) == 22050 &&/* taxa */
                     ler_u16le(fmt + 14) == 16;    /* bits */
        } else if (memcmp(dados + pos, "data", 4) == 0) {
            pcm_inicio = pos + 8;
            pcm_bytes = chunk;
        }
        pos += 8 + chunk + (chunk & 1); /* chunks tem alinhamento par */
    }
    if (!fmt_ok || pcm_bytes == 0 || (pcm_bytes & 1) != 0) {
        free(dados);
        return NULL;
    }
    memmove(dados, dados + pcm_inicio, pcm_bytes);
    *out_bytes = pcm_bytes;
    return dados;
}

static int dsp_disponivel(void) {
    /* Sem dspfirm.cdc no SD o NDSP pode crashar em titulo instalado
     * (o HBL fornece DSP, por isso no .3dsx funcionava). Sem o
     * arquivo: silencio, app segue normal. */
    FILE *f = fopen("sdmc:/3ds/dspfirm.cdc", "rb");
    if (!f) return 0;
    fclose(f);
    return 1;
}

void audio_init(void) {
    unsigned char *pcm;
    u32 bytes = 0;
    float mix[12] = {1.0f, 1.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                     0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};

    if (g_ligado) return;
    pcm = ler_wav_pcm(AUDIO_ARQUIVO, &bytes);
    if (pcm == NULL) return; /* sem BGM: app segue em silencio */

    g_pcm = linearAlloc(bytes);
    if (g_pcm == NULL) { free(pcm); return; }
    memcpy(g_pcm, pcm, bytes);
    free(pcm);
    if (!dsp_disponivel() || ndspInit() != 0) { /* DSP indisponivel: sem musica */
        linearFree(g_pcm);
        g_pcm = NULL;
        return;
    }
    DSP_FlushDataCache(g_pcm, bytes); /* DSP le fora do cache da CPU */
    ndspSetOutputMode(NDSP_OUTPUT_STEREO);
    ndspChnReset(AUDIO_CHN);
    ndspChnSetInterp(AUDIO_CHN, NDSP_INTERP_LINEAR);
    ndspChnSetRate(AUDIO_CHN, AUDIO_TAXA);
    ndspChnSetFormat(AUDIO_CHN, NDSP_FORMAT_MONO_PCM16);
    ndspChnSetMix(AUDIO_CHN, mix); /* mono nos dois lados */

    memset(&g_wave, 0, sizeof(g_wave));
    g_wave.data_vaddr = g_pcm;
    g_wave.nsamples = bytes / sizeof(s16);
    g_wave.looping = true; /* loop por hardware, sem corte */
    g_wave.status = NDSP_WBUF_FREE;
    ndspChnWaveBufAdd(AUDIO_CHN, &g_wave);

    g_pausado = 0;
    g_ligado = 1;
}

void audio_pausar(int pausar) {
    if (!g_ligado) return;
    pausar = pausar ? 1 : 0;
    if (pausar == g_pausado) return; /* so chama o DSP na mudanca */
    g_pausado = pausar;
    ndspChnSetPaused(AUDIO_CHN, pausar != 0);
}

void audio_exit(void) {
    if (!g_ligado) return;
    g_ligado = 0;
    ndspChnSetPaused(AUDIO_CHN, true);
    ndspChnWaveBufClear(AUDIO_CHN);
    ndspExit();
    if (g_pcm != NULL) {
        linearFree(g_pcm);
        g_pcm = NULL;
    }
}
