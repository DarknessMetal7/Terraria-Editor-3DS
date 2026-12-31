#!/bin/sh
# Checagens estaticas no PC (stubs em tools/stubs/). NAO compila o
# app de verdade — o build real e o GitHub Actions.
# Uso: sh tools/check_sintaxe.sh
set -e
cd "$(dirname "$0")/.."

echo "== sintaxe (gcc -fsyntax-only, stubs) =="
# todos os .c do app; lodepng.c e codigo de terceiros (zlib), sem -Wall
for f in source/*.c; do
    case "$f" in
        *lodepng.c) gcc -fsyntax-only -std=gnu11 -w -I tools/stubs -I source "$f" ;;
        *)          gcc -fsyntax-only -std=gnu11 -Wall -I tools/stubs -I source "$f" ;;
    esac
    echo "  ok $f"
done

echo "== contagem de itens =="
python3 -c "
s=open('source/itens_gerados.h').read()
n=s.count(chr(34)+chr(114)+'omfs:/sprites/')
print('itens na base gerada:', n)
assert n == 420, 'base tem que ter exatamente 420 itens'
# campos ..., maxStack, injetavel, vitrine, sprite:
# escrita bloqueada => injetavel=0 em todos; vitrine=1 so nos 2
# itens que nao existem no 3DS (Zenith, Snowfall Block)
assert s.count(', 0, 1, '+chr(34)+'romfs:/sprites/') == 2, 'vitrine tem que ser exatamente 2'
assert s.count(', 0, 0, '+chr(34)+'romfs:/sprites/') == 418, 'injetavel tem que ser 0 em todos'
print('  ok 418 do 3DS + 2 de contorno vermelho, nenhum injetavel')
"

echo "== trava de seguranca: camada de save sem escrita =="
# Enquanto o formato nao estiver confirmado, source/save.c nao pode
# conter abertura de arquivo p/ escrita nem API de escrita do FS.
if grep -vE '^\s*\*' source/save.c | grep -nE 'fopen|fwrite|FSUSER_|ARCHIVE_'; then
    echo "ERRO: source/save.c contem acesso a arquivo/FS (ver save.h)"
    exit 1
fi
echo "  ok: save.c so le diretorio (diagnostico)"

echo "== RSF / arte final =="
python3 -c "
import struct
rsf=open('TerrariaEditor3DSReal.rsf').read()
assert 'UniqueId: 0xFF404' in rsf, 'UniqueId mudou!'
assert 'SystemMode: 64MB' in rsf, 'SystemMode tem que ser 64MB (todos os modelos)'
assert 'RootPath: romfs' in rsf, 'RomFs.RootPath sumiu'
assert 'dsp::DSP' in rsf, 'dsp::DSP sumiu do RSF (BGM NDSP no .cia)'
import wave
for path, maximo, canais, taxa in [('banner.wav', 3.0, 2, 44100), ('romfs/bgm.wav', None, 1, 22050)]:
    w = wave.open(path)
    assert w.getnchannels() == canais, path + ': canais errados'
    assert w.getframerate() == taxa, path + ': taxa errada'
    assert w.getsampwidth() == 2, path + ': tem que ser 16 bits'
    dur = w.getnframes() / w.getframerate()
    assert dur > 0.5, path + ': curto demais'
    if maximo is not None:
        assert dur <= maximo, '%s: %.2fs passa do limite do banner' % (path, dur)
    print('  ok', path, taxa, 'Hz', canais, 'canais 16 bits %.2fs' % dur)
for path, esperado in [('banner.png',(256,128)), ('icon.png',(48,48)),
                       ('gfx/top.png',(400,240)), ('gfx/bottom.png',(320,240)),
                       ('gfx/logo_team.png',(400,240))]:
    d=open(path,'rb').read(24)
    assert d[:8]==b'\x89PNG\r\n\x1a\n', path+' nao e PNG'
    w,h=struct.unpack('>II', d[16:24])
    assert (w,h)==esperado, '%s: %sx%s, esperado %s' % (path,w,h,esperado)
    print('  ok', path, str(w)+'x'+str(h))
print('  ok RSF: UniqueId 0xFF404, 64MB, RomFs romfs, dsp::DSP')
"

echo "== atlas: logo Team Darkness Metal ao fim (idx 2) =="
python3 -c "
linhas=[l.strip() for l in open('gfx/sprites.t3s') if l.strip() and not l.startswith('--')]
assert linhas==['top.png','bottom.png','logo_team.png'], linhas
print('  ok sprites.t3s: top=0 bottom=1 logo_team=2')
"

echo "== Makefile: travas conhecidas =="
grep -q '^DATA :=$' Makefile || { echo "ERRO: DATA tem que ficar vazio (CSV em data/ quebraria o bin2o)"; exit 1; }
grep -q 'LIBS := -lcitro2d -lcitro3d -lctru -lm' Makefile || { echo "ERRO: ordem das libs mudou"; exit 1; }
if grep -q 'mkromfs3ds' Makefile .github/workflows/build.yml; then
    # so pode aparecer em comentario explicando o que NAO fazer
    if grep -vE '^\s*#' Makefile .github/workflows/build.yml | grep -q 'mkromfs3ds'; then
        echo "ERRO: mkromfs3ds em uso (makerom rejeita RomFS sem IVFC)"
        exit 1
    fi
fi
echo "  ok Makefile"
# Som oficial da logo (riff aprovado 2026-12-29): embutido
# 22050 Hz, toca na logo, para antes da BGM, falha silenciosa.
python3 -c "
main=open('source/main.c').read(); som=open('source/logo_som.c').read(); dados=open('source/logo_som_data.h').read()
assert 'logo_som_tocar();' in main and 'logo_som_parar();' in main
assert main.index('logo_som_tocar();') < main.index('logo_som_parar();')
assert 'LOGO_SOM_VOLUME 0.55f' in som and 'ndspExit();' in som
assert 'dspfirm.cdc' in som and '22050 Hz' in dados
efeito=open('source/logo_efeito.h').read()
assert 'logo_efeito_escala' in main and 'logo_efeito_alfa' in main and 'logo_efeito_brilho' in main
assert '0.958f' in efeito and 'escala > 1.0f ? 1.0f' in efeito
print('  ok som/efeito da logo: riff, fade/zoom/brilho, parar antes da BGM')
"
echo "OK"

# Intro desenvolvedora (2026-12-30): etapa "Team Darkness Metal
# Apresenta" (90 quadros) antes da logo com riff; intro inteira
# NAO pulavel (botao/toque consumido), HOME via aptMainLoop.
python3 -c "
main=open('source/main.c').read(); efeito=open('source/logo_efeito.h').read()
assert 'LOGO_APRESENTA_QUADROS 90' in efeito and 'logo_apresenta_alfa' in main
assert main.index('\"Apresenta\"') < main.index('logo_som_tocar();')
assert 'hidKeysDown() != 0) break' not in main and 'para pular' not in main
print('  ok intro: Apresenta 90q + logo 144q nao pulavel, riff depois do texto')
"
