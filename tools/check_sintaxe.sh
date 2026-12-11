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
assert n >= 60, 'base curta demais'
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
for path, esperado in [('banner.png',(256,128)), ('icon.png',(48,48)),
                       ('gfx/top.png',(400,240)), ('gfx/bottom.png',(320,240))]:
    d=open(path,'rb').read(24)
    assert d[:8]==b'\x89PNG\r\n\x1a\n', path+' nao e PNG'
    w,h=struct.unpack('>II', d[16:24])
    assert (w,h)==esperado, '%s: %sx%s, esperado %s' % (path,w,h,esperado)
    print('  ok', path, str(w)+'x'+str(h))
print('  ok RSF: UniqueId 0xFF404, 64MB, RomFs romfs')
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
echo "OK"
