#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verifica base de itens + icones do Terraria Editor 3DS.
Uso: python3 tools/verificar_sprites.py
Checa: contagem CSV=header=PNGs=zip=manifesto, IDs unicos, maxStack>0,
PNG 32x32 valido, sha256 do manifesto, vitrine nunca injetavel.
Sai com codigo 1 se algo falhar."""
import csv, hashlib, os, re, sys, zipfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
erros = []
def checa(cond, msg):
    print(("OK  " if cond else "ERRO") + " " + msg)
    if not cond: erros.append(msg)

with open(os.path.join(RAIZ, "data/itens.csv"), encoding="utf-8") as f:
    linhas = list(csv.DictReader(f))
checa(len(linhas) == 420, "CSV com 420 itens (achou %d)" % len(linhas))
ids = [int(l["id_interno"]) for l in linhas]
checa(len(ids) == len(set(ids)), "IDs unicos")
checa(all(int(l["max_stack"]) > 0 for l in linhas), "max_stack > 0 em todos")
checa(all(l["injetavel"] == "0" for l in linhas),
      "injetavel=0 em todos (escrita em save nao confirmada)")
checa(sum(int(l["vitrine"]) for l in linhas) == 2, "2 itens de vitrine")

with open(os.path.join(RAIZ, "source/itens_gerados.h"), encoding="utf-8") as f:
    header = f.read()
checa(header.count('"romfs:/sprites/') == len(linhas),
      "header com %d entradas" % len(linhas))
checa("#define NUM_SPRITES_GERADOS %d" % len(linhas) in header,
      "NUM_SPRITES_GERADOS confere")

pngs = sorted(x for x in os.listdir(os.path.join(RAIZ, "romfs/sprites"))
              if x.endswith(".png"))
checa(len(pngs) == len(linhas), "romfs/sprites com %d PNGs" % len(pngs))
from PIL import Image
tamanhos_ok = True
for nome in pngs:
    with Image.open(os.path.join(RAIZ, "romfs/sprites", nome)) as im:
        if im.size != (32, 32) or im.format != "PNG": tamanhos_ok = False
checa(tamanhos_ok, "todos os PNGs sao 32x32")

with open(os.path.join(RAIZ, "romfs/sprites/manifesto.csv"), encoding="utf-8") as f:
    manifesto = list(csv.DictReader(f))
checa(len(manifesto) == len(linhas), "manifesto com %d linhas" % len(linhas))
sha_ok = True
for m in manifesto:
    caminho = os.path.join(RAIZ, "romfs", m["arquivo"])
    with open(caminho, "rb") as f: dados = f.read()
    if hashlib.sha256(dados).hexdigest() != m["sha256"]: sha_ok = False
checa(sha_ok, "sha256 do manifesto confere com os PNGs")

with zipfile.ZipFile(os.path.join(RAIZ, "tools/sprites.zip")) as z:
    nomes = z.namelist()
    pngs_zip = [n for n in nomes if n.endswith(".png")]
    checa(len(pngs_zip) == len(linhas), "sprites.zip com %d PNGs" % len(pngs_zip))
    checa("sprites/manifesto.csv" in nomes and "MANIFESTO.txt" in nomes,
          "sprites.zip contem manifesto.csv e MANIFESTO.txt")
    checa(z.testzip() is None, "sprites.zip integro (CRC)")

print("\nRESULTADO:", "FALHOU (%d erros)" % len(erros) if erros else "TUDO OK")
sys.exit(1 if erros else 0)
