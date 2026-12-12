#pragma once

/* Som do Terraria Editor 3DS (pedido do Guigo, 2026-12-12).
 *
 * BGM: "terraria-animada" criada por nos, embutida no romfs como
 * romfs:/bgm.wav (22050 Hz, mono, PCM 16 bits, ~13,7 s), tocando em
 * LOOP por hardware (NDSP, um unico wavebuf com looping) na tela
 * principal (grade de itens). Fora da tela principal (confirmacao,
 * diagnostico, resultado, teclado de busca) o canal e pausado e
 * retoma do mesmo ponto ao voltar — sem thread, sem decodificar em
 * tempo real: o PCM inteiro (~590 KB) vai para a memoria linear uma
 * unica vez, leve para todos os modelos (Old 3DS incluso).
 *
 * Som do banner (HOME Menu, so no .cia instalado): banner.wav na
 * raiz do projeto (22050 Hz mono, ~2,8 s), embutido pelo bannertool
 * no build (.github/workflows/build.yml) — nao e este modulo.
 *
 * Se qualquer coisa falhar (sem romfs, WAV invalido, NDSP
 * indisponivel), o app continua normal, sem musica e sem erro.
 * Audio nunca toca no save (escrita continua BLOQUEADA, save.h).
 *
 * ASCII: sem acentos em nenhuma string. */

void audio_init(void);           /* carrega romfs:/bgm.wav e toca em loop */
void audio_pausar(int pausar);   /* 1 = pausa o canal, 0 = retoma */
void audio_exit(void);           /* para o canal e desliga o NDSP */
