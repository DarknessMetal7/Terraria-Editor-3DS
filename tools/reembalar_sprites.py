#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reembala os icones originais do Terraria Editor 3DS.

Uso: python3 tools/reembalar_sprites.py

Le romfs/sprites/NNNN.png + data/itens.csv e regenera:
- romfs/sprites/manifesto.csv (sha256 de cada PNG)
- tools/sprites.zip (sprites/NNNN.png + sprites/manifesto.csv
  + MANIFESTO.txt), que e o que o GitHub Actions extrai p/ romfs/.

Use depois de melhorar qualquer icone a mao, sem rodar o gerador
completo (tools/gerar_itens.py), que recriaria base e icones.
Nao altera itens.csv nem itens_gerados.h.
"""
import csv
import hashlib
import io
import os
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(RAIZ, "data/itens.csv"), encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))

    manifesto = io.StringIO()
    mw = csv.writer(manifesto)
    mw.writerow(["arquivo", "id_interno", "nome_en", "sha256"])
    arquivos = []
    for linha in linhas:
        rel = linha["arquivo_sprite"]  # sprites/NNNN.png
        caminho = os.path.join(RAIZ, "romfs", rel)
        with open(caminho, "rb") as f:
            dados = f.read()
        mw.writerow([rel, linha["id_interno"], linha["nome_en"],
                     hashlib.sha256(dados).hexdigest()])
        arquivos.append((rel, dados))

    texto_manifesto = manifesto.getvalue()
    with open(os.path.join(RAIZ, "romfs/sprites/manifesto.csv"),
              "w", encoding="utf-8", newline="") as f:
        f.write(texto_manifesto)

    zip_path = os.path.join(RAIZ, "tools/sprites.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, dados in arquivos:
            z.writestr(rel, dados)
        z.writestr("sprites/manifesto.csv", texto_manifesto)
        z.writestr("MANIFESTO.txt",
                   "Icones ORIGINAIS do Terraria Editor 3DS "
                   "(pixel-art nossa, nao sao sprites oficiais).\n"
                   "Extrair na raiz do projeto: "
                   "unzip -o tools/sprites.zip -d romfs\n")
    print("reembalados %d icones -> tools/sprites.zip" % len(arquivos))


if __name__ == "__main__":
    main()
