#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Terraria Editor 3DS - gerador da base de itens + icones originais.
por DarknessMetal7 (dados/sprites, 2026-12-11)

FONTES (ver docs/itens-e-sprites.md para URLs e licenca):
- IDs/nomes EN/internos 1..363: Terraria Wiki (Fandom) "Item IDs".
- Nomes pt-BR 1..200: Terraria Wiki pt "IDs de Item" (a pagina trunca em 200).
- IDs negativos -48..-1: guia Steam "Terraria Item IDs" (ferramentas de
  minerio alternativo da 1.2). Confianca media: nao e fonte oficial.
- Exclusivos 3DS 5017/5058/5064/5075 e 739/743/2002: paginas individuais
  da wiki citadas no doc.
- maxStack: tabela old-gen/3DS da wiki (equip 1; moedas 100, platina 999;
  invocacao 20; pocoes/comida 30; consumiveis/moveis 99; blocos/municao/
  material 999) + excecoes pontuais citadas no doc. E regra geral com
  excecoes: cada linha leva confianca e observacao.

ICONES: pixel-art ORIGINAL gerada por este codigo, redesenhada item a
item (silhueta + cor caracteristica + detalhe marcante de cada item). NAO sao sprites oficiais do Terraria e nao devem
ser descritos como tal. Sprites oficiais sao obra da Re-Logic; a licenca
CC BY-NC-SA do texto da wiki nao cobre automaticamente esses assets.

Saidas:
- data/itens.csv
- source/itens_gerados.h
- romfs/sprites/NNNN.png (32x32) + romfs/sprites/manifesto.csv
- tools/sprites.zip (sprites/NNNN.png + manifesto.csv + MANIFESTO.txt)
"""
import csv, hashlib, io, os, unicodedata, zipfile
from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --- IDs negativos -48..-1 (ordem crescente) ---
NEG = ["Platinum Bow","Platinum Hammer","Platinum Axe","Platinum Shortsword",
"Platinum Broadsword","Platinum Pickaxe","Tungsten Bow","Tungsten Hammer",
"Tungsten Axe","Tungsten Shortsword","Tungsten Broadsword","Tungsten Pickaxe",
"Lead Bow","Lead Hammer","Lead Axe","Lead Shortsword","Lead Broadsword",
"Lead Pickaxe","Tin Bow","Tin Hammer","Tin Axe","Tin Shortsword",
"Tin Broadsword","Tin Pickaxe","Yellow Phasesaber","White Phasesaber",
"Purple Phasesaber","Green Phasesaber","Red Phasesaber","Blue Phasesaber",
"Copper Bow","Copper Hammer","Copper Axe","Copper Shortsword",
"Copper Broadsword","Copper Pickaxe","Silver Bow","Silver Hammer",
"Silver Axe","Silver Shortsword","Silver Broadsword","Silver Pickaxe",
"Gold Bow","Gold Hammer","Gold Axe","Gold Shortsword","Gold Broadsword",
"Gold Pickaxe"]
# pt-BR reaproveitado da lista atual source/itens.h (so onde casa)
NEG_PT = {"Copper Pickaxe":"Picareta de Cobre","Silver Pickaxe":"Picareta de Prata",
"Gold Pickaxe":"Picareta de Ouro","Copper Axe":"Machado de Cobre",
"Copper Broadsword":"Espada de Cobre","Silver Broadsword":"Espada de Prata",
"Gold Broadsword":"Espada de Ouro","Copper Hammer":"Martelo de Cobre"}

# --- IDs 1..363 (nome EN; interno derivado, excecoes em INTERNO_EXC) ---
EN = """Iron Pickaxe|Dirt Block|Stone Block|Iron Broadsword|Mushroom|Iron Shortsword|Iron Hammer|Torch|Wood|Iron Axe|Iron Ore|Copper Ore|Gold Ore|Silver Ore|Copper Watch|Silver Watch|Gold Watch|Depth Meter|Gold Bar|Copper Bar|Silver Bar|Iron Bar|Gel|Wooden Sword|Wooden Door|Stone Wall|Acorn|Lesser Healing Potion|Life Crystal|Dirt Wall|Bottle|Wooden Table|Furnace|Wooden Chair|Iron Anvil|Work Bench|Goggles|Lens|Wooden Bow|Wooden Arrow|Flaming Arrow|Shuriken|Suspicious Looking Eye|Demon Bow|War Axe of the Night|Light's Bane|Unholy Arrow|Chest|Band of Regeneration|Magic Mirror|Jester's Arrow|Angel Statue|Cloud in a Bottle|Hermes Boots|Enchanted Boomerang|Demonite Ore|Demonite Bar|Heart|Corrupt Seeds|Vile Mushroom|Ebonstone Block|Grass Seeds|Sunflower|Vilethorn|Starfury|Purification Powder|Vile Powder|Rotten Chunk|Worm Tooth|Worm Food|Copper Coin|Silver Coin|Gold Coin|Platinum Coin|Fallen Star|Copper Greaves|Iron Greaves|Silver Greaves|Gold Greaves|Copper Chainmail|Iron Chainmail|Silver Chainmail|Gold Chainmail|Grappling Hook|Chain|Shadow Scale|Piggy Bank|Mining Helmet|Copper Helmet|Iron Helmet|Silver Helmet|Gold Helmet|Wood Wall|Wood Platform|Flintlock Pistol|Musket|Musket Ball|Minishark|Iron Bow|Shadow Greaves|Shadow Scalemail|Shadow Helmet|Nightmare Pickaxe|The Breaker|Candle|Copper Chandelier|Silver Chandelier|Gold Chandelier|Mana Crystal|Lesser Mana Potion|Band of Starpower|Flower of Fire|Magic Missile|Dirt Rod|Shadow Orb|Meteorite|Meteorite Bar|Hook|Flamarang|Molten Fury|Volcano|Molten Pickaxe|Meteor Helmet|Meteor Suit|Meteor Leggings|Bottled Water|Space Gun|Rocket Boots|Gray Brick|Gray Brick Wall|Red Brick|Red Brick Wall|Clay Block|Blue Brick|Blue Brick Wall|Chain Lantern|Green Brick|Green Brick Wall|Pink Brick|Pink Brick Wall|Gold Brick|Gold Brick Wall|Silver Brick|Silver Brick Wall|Copper Brick|Copper Brick Wall|Spike|Water Candle|Book|Cobweb|Necro Helmet|Necro Breastplate|Necro Greaves|Bone|Muramasa|Cobalt Shield|Aqua Scepter|Lucky Horseshoe|Shiny Red Balloon|Harpoon|Spiky Ball|Ball O' Hurt|Blue Moon|Handgun|Water Bolt|Bomb|Dynamite|Grenade|Sand Block|Glass|Sign|Ash Block|Obsidian|Hellstone|Hellstone Bar|Mud Block|Sapphire|Ruby|Emerald|Topaz|Amethyst|Diamond|Glowing Mushroom|Star|Ivy Whip|Breathing Reed|Flipper|Healing Potion|Mana Potion|Blade of Grass|Thorn Chakram|Obsidian Brick|Obsidian Skull|Mushroom Grass Seeds|Jungle Grass Seeds|Wooden Hammer|Star Cannon|Blue Phaseblade|Red Phaseblade|Green Phaseblade|Purple Phaseblade|White Phaseblade|Yellow Phaseblade|Meteor Hamaxe|Empty Bucket|Water Bucket|Lava Bucket|Jungle Rose|Stinger|Vine|Feral Claws|Anklet of the Wind|Staff of Regrowth|Hellstone Brick|Whoopie Cushion|Shackle|Molten Hamaxe|Flamelash|Phoenix Blaster|Sunfury|Hellforge|Clay Pot|Nature's Gift|Bed|Silk|Lesser Restoration Potion|Restoration Potion|Jungle Hat|Jungle Shirt|Jungle Pants|Molten Helmet|Molten Breastplate|Molten Greaves|Meteor Shot|Sticky Bomb|Black Lens|Sunglasses|Wizard Hat|Top Hat|Tuxedo Shirt|Tuxedo Pants|Summer Hat|Bunny Hood|Plumber's Hat|Plumber's Shirt|Plumber's Pants|Hero's Hat|Hero's Shirt|Hero's Pants|Fish Bowl|Archaeologist's Hat|Archaeologist's Jacket|Archaeologist's Pants|Black Thread|Green Thread|Ninja Hood|Ninja Shirt|Ninja Pants|Leather|Red Hat|Goldfish|Robe|Robot Hat|Gold Crown|Hellfire Arrow|Sandgun|Guide Voodoo Doll|Diving Helmet|Familiar Shirt|Familiar Pants|Familiar Wig|Demon Scythe|Night's Edge|Dark Lance|Coral|Cactus|Trident|Silver Bullet|Throwing Knife|Spear|Blowpipe|Glowstick|Seed|Wooden Boomerang|Aglet|Sticky Glowstick|Poisoned Knife|Obsidian Skin Potion|Regeneration Potion|Swiftness Potion|Gills Potion|Ironskin Potion|Mana Regeneration Potion|Magic Power Potion|Featherfall Potion|Spelunker Potion|Invisibility Potion|Shine Potion|Night Owl Potion|Battle Potion|Thorns Potion|Water Walking Potion|Archery Potion|Hunter Potion|Gravitation Potion|Gold Chest|Daybloom Seeds|Moonglow Seeds|Blinkroot Seeds|Deathweed Seeds|Waterleaf Seeds|Fireblossom Seeds|Daybloom|Moonglow|Blinkroot|Deathweed|Waterleaf|Fireblossom|Shark Fin|Feather|Tombstone|Mime Mask|Antlion Mandible|Illegal Gun Parts|The Doctor's Shirt|The Doctor's Pants|Golden Key|Shadow Chest|Shadow Key|Obsidian Brick Wall|Jungle Spores|Loom|Piano|Dresser|Bench|Bathtub|Red Banner|Green Banner|Blue Banner|Yellow Banner|Lamp Post|Tiki Torch|Barrel|Chinese Lantern|Cooking Pot|Safe|Skull Lantern|Trash Can|Candelabra|Pink Vase|Mug|Keg|Ale|Bookcase|Throne|Bowl|Bowl of Soup|Toilet|Grandfather Clock|Armor Statue|Goblin Battle Standard|Tattered Cloth|Sawmill""".split("|")
INTERNO_EXC = {"Volcano":"FieryGreatsword","Chain":"Chain","Heart":"Heart",
"Star":"Star","Seed":"Seed","Robe":"Robe","Ale":"Ale","Mug":"Mug","Keg":"Keg",
"Safe":"Safe","Bone":"Bone","Vine":"Vine","Hook":"Hook","Book":"Book",
"Sign":"Sign","Wood":"Wood","Gel":"Gel","Silk":"Silk","Coral":"Coral",
"Cactus":"Cactus","Leather":"Leather","Feather":"Feather","Glass":"Glass",
"Obsidian":"Obsidian","Cobweb":"Cobweb","Muramasa":"Muramasa","Trident":"Trident",
"Spear":"Spear","Aglet":"Aglet","Shackle":"Shackle","Flipper":"Flipper",
"Stinger":"Stinger","Sunflower":"Sunflower","Goldfish":"Goldfish",
"Daybloom":"Daybloom","Moonglow":"Moonglow","Blinkroot":"Blinkroot",
"Deathweed":"Deathweed","Waterleaf":"Waterleaf","Fireblossom":"Fireblossom",
"Spike":"Spike","Torch":"Torch","Bottle":"Bottle","Furnace":"Furnace",
"Chest":"Chest","Acorn":"Acorn","Lens":"Lens","Goggles":"Goggles",
"Musket":"Musket","Minishark":"Minishark","Harpoon":"Harpoon",
"Handgun":"Handgun","Bomb":"Bomb","Dynamite":"Dynamite","Grenade":"Grenade",
"Mushroom":"Mushroom","Meteorite":"Meteorite","Hellstone":"Hellstone",
"Sapphire":"Sapphire","Ruby":"Ruby","Emerald":"Emerald","Topaz":"Topaz",
"Amethyst":"Amethyst","Diamond":"Diamond","Bed":"Bed","Bench":"Bench",
"Barrel":"Barrel","Throne":"Throne","Toilet":"Toilet","Bathtub":"Bathtub",
"Dresser":"Dresser","Piano":"Piano","Loom":"Loom","Sawmill":"Sawmill",
"Bookcase":"Bookcase","Candle":"Candle","Tombstone":"Tombstone"}

# --- pt-BR 1..200 (wiki pt "IDs de Item"; 69 aparece como ** na fonte) ---
PT200 = """Picareta de Ferro|Bloco de Terra|Bloco de Pedra|Espada Larga de Ferro|Cogumelo|Espada Curta de Ferro|Martelo de Ferro|Tocha|Madeira|Machado de Ferro|Minério de Ferro|Minério de Cobre|Minério de Ouro|Minério de Prata|Relógio de Cobre|Relógio de Prata|Relógio de Ouro|Medidor de Profundidade|Barra de Ouro|Barra de Cobre|Barra de Prata|Barra de Ferro|Gel|Espada de Madeira|Porta de Madeira|Parede de Pedra|Bolota|Poção de Cura Simples|Cristal da Vida|Parede de Terra|Garrafa|Mesa de Madeira|Fornalha|Cadeira de Madeira|Bigorna de Ferro|Bancada de Trabalho|Óculos de Proteção|Lente|Arco de Madeira|Flecha de Madeira|Flecha Flamejante|Estrela Ninja|Olho Suspeito|Arco Demoníaco|Machado de Guerra da Noite|Destruidor da Luz|Flecha Profana|Baú|Pulseira da Regeneração|Espelho Mágico|Flecha do Jester|Estátua de Anjo|Nuvem na Garrafa|Botas de Hermes|Bumerangue Encantado|Minério de Demonita|Barra de Demonita|Coração|Sementes Corrompidas|Cogumelo Infame|Bloco de Pedra Negra|Sementes de Grama|Girassol|Espinho Infame|Fúria das Estrelas|Pó Purificador|Pó Infame|Pedaço Podre|Presa de Verme|Comida de Verme|Moeda de Cobre|Moeda de Prata|Moeda de Ouro|Moeda de Platina|Estrela Caída|Grevas de Cobre|Grevas de Ferro|Grevas de Prata|Grevas de Ouro|Cota de Malha de Cobre|Cota de Malha de Ferro|Cota de Malha de Prata|Cota de Malha de Ouro|Gancho com Corrente|Corrente|Placa das Sombras|Porquinho|Capacete de Minerador|Elmo de Cobre|Elmo de Ferro|Elmo de Prata|Elmo de Ouro|Parede de Madeira|Plataforma de Madeira|Pistola Antiga|Mosquete|Bola de Mosquete|Mini-tubarão|Arco de Ferro|Grevas das Sombras|Armadura de Placas das Sombras|Elmo das Sombras|Picareta de Pesadelos|O Batedor|Vela|Lustre de Cobre|Lustre de Prata|Lustre de Ouro|Cristal de Mana|Poção de Mana Simples|Pulseira do Poder das Estrelas|Flor de Fogo|Míssil Mágico|Bastão de Terra|Esfera das Sombras|Meteorito|Barra de Meteoritos|Gancho|Bumerangue Flamejante|Fúria Derretida|Montante Flamejante|Picareta Derretida|Elmo de Meteoro|Armadura do Meteoro|Calças de Meteoro|Água Engarrafada|Arma Espacial|Botas Foguete|Tijolo Cinza|Parede de Tijolos Cinzas|Tijolo Vermelho|Parede de Tijolos Vermelhos|Bloco de Argila|Tijolo Azul|Parede de Tijolos Azuis|Lanterna com Corrente|Tijolo Verde|Parede de Tijolos Verdes|Tijolo Cor-de-rosa|Parede de Tijolos Cor-de-rosa|Tijolo de Ouro|Parede de Tijolos de Ouro|Tijolo de Prata|Parede de Tijolos de Prata|Tijolo de Cobre|Parede de Tijolos de Cobre|Espinho|Vela d'água|Livro|Teia de Aranha|Elmo Necrosado|Peitoral Necrosado|Grevas Necrosadas|Osso|Muramasa|Escudo de Cobalto|Cetro d'água|Ferradura da Sorte|Balão Vermelho Brilhante|Arpão|Bola com Espinhos|Bola de Dor|Lua Azul|Arma|Raio d'água|Bomba|Dinamite|Granada|Bloco de Areia|Vidro|Aviso|Bloco de Cinzas|Obsidiana|Pedra Infernal|Barra de Pedra Infernal|Bloco de Lama|Safira|Rubi|Esmeralda|Topázio|Ametista|Diamante|Cogumelo Brilhante|Estrela|Chicote de Hera|Snorkel de Junco|Nadadeira|Poção de Cura|Poção de Mana|Folha de Grama|Chakram com Espinhos|Tijolo de Obsidiana|Caveira de Obsidiana|Sementes de Grama de Cogumelo|Sementes de Grama da Selva|Martelo de Madeira|Canhão de Estrelas|Espada de Luz Azul|Espada de Luz Vermelha|Espada de Luz Verde""".split("|")

# extras confirmados fora do intervalo 1..363:
# (id, nome_en, interno, nome_pt, categoria, maxStack, disp, vitrine, fonte, conf, obs)
EXTRAS = [
 (739,"Amethyst Staff","AmethystStaff","Cajado de Ametista","Armas",1,"sim_3ds",0,"wiki_en_gems_e_pagina_item","alta","1.2 (604-1613), dentro do equivalente 1.2.1 do 3DS; pt da lista atual itens.h"),
 (743,"Ruby Staff","RubyStaff","Cajado de Rubi","Armas",1,"sim_3ds",0,"wiki_en_gems_e_pagina_item","alta","idem 739"),
 (2002,"Worm","Worm","","Diversos",999,"sim_3ds",0,"wiki_en_worm+3ds_pos_1.2.1","media","critters/isca 1.2.3-1.2.4 listados no conteudo pos-1.2.1 do 3DS; nome pt nao confirmado"),
 (5017,"Soul of Blight","SoulofBlight","Alma da corrosão","Material",999,"exclusivo_3ds",0,"wiki_pt_alma_da_corrosao","alta","ID exclusivo old-gen/3DS; colide com IDs 1.4 do PC, nao confundir"),
 (5058,"Egg Cannon","EggCannon","Canhão de ovos","Armas",1,"exclusivo_3ds",0,"wiki_pt_canhao_de_ovos","alta","exclusivo 3DS/Windows Phone"),
 (5064,"Cursed Stuffing","CursedStuffing","Recheio amaldiçoado","Diversos",20,"exclusivo_3ds",0,"wiki_pt_recheio_amaldicoado","alta","invocacao de chefe sazonal; maxStack pela regra de invocacao (20)"),
 (5075,"Zapinator","Zapinator","Zapinador","Armas",1,"exclusivo_3ds",0,"wiki_en_zapinator+pt_versao_3ds","alta","exclusivo 3DS"),
 (4956,"Zenith","Zenith","","Armas",1,"nao_3ds_posterior",1,"busca_item_ids_1.4","alta","VITRINE: item 1.4, nao existe no 3DS; nunca injetavel"),
 (3755,"Snowfall Block","SnowfallBlock","","Blocos",999,"nao_3ds_posterior",1,"wiki_en_snowfall_block","alta","VITRINE: ID 3755 (faixa 1.3.2), posterior ao 3DS; nunca injetavel"),
]

def interno(nome):
    if nome in INTERNO_EXC: return INTERNO_EXC[nome]
    return nome.replace(" ","").replace("'","").replace("-","")

# excecoes de maxStack com fonte pontual (ver doc): nome_en -> (max, obs)
MAX_EXC = {
 "Bomb":(100,"excecao: tabela de explosivos (archive) da 100, nao 99"),
 "Sticky Bomb":(100,"excecao: idem Bomb"),
 "Dynamite":(30,"excecao: historico do item, 1.2 subiu de 5 para 30"),
 "Grenade":(99,"tabela de explosivos (archive)"),
 "Copper Coin":(100,"moedas de cobre/prata/ouro empilham 100"),
 "Silver Coin":(100,"moedas de cobre/prata/ouro empilham 100"),
 "Gold Coin":(100,"moedas de cobre/prata/ouro empilham 100"),
 "Platinum Coin":(999,"moeda de platina empilha 999 (old-gen/3DS)"),
 "Suspicious Looking Eye":(20,"invocacao de chefe: regra 20"),
 "Worm Food":(20,"invocacao de chefe: regra 20"),
 "Goblin Battle Standard":(20,"invocacao de evento: regra 20"),
 "Lesser Mana Potion":(50,"pocao de mana empilha mais que 30 (50/75/99 por tier); tier menor=50, confirmar no jogo"),
 "Mana Potion":(75,"pocao de mana empilha mais que 30 (50/75/99 por tier); tier medio=75, confirmar no jogo"),
 "Life Crystal":(99,"consumivel permanente; lista atual ja usava 99"),
 "Mana Crystal":(99,"consumivel permanente; por analogia ao Life Crystal, confirmar"),
}
ARMAS = ["Sword","Broadsword","Shortsword","Bow","Repeater","Pistol","Musket",
 "Minishark","Cannon","Scepter","Phaseblade","Phasesaber","Boomerang","Chakram",
 "Flamarang","Starfury","Muramasa","Vilethorn","Harpoon","Handgun","Sandgun",
 "Blowpipe","Trident","Spear","Lance","Scythe","Space Gun","Phoenix Blaster",
 "Flower of Fire","Magic Missile","Water Bolt","Flamelash","Sunfury",
 "Blue Moon","Ball O' Hurt","Blade of Grass","Night's Edge","Light's Bane",
 "Volcano","Molten Fury","Demon Bow","War Axe of the Night"]
FERRAMENTAS = ["Pickaxe","Axe","Hammer","Hamaxe","Dirt Rod","Staff of Regrowth",
 "The Breaker","Breathing Reed","Grappling Hook","Ivy Whip","Empty Bucket",
 "Water Bucket","Lava Bucket"]
EQUIP = ["Helmet","Hat","Hood","Mask","Breastplate","Chainmail","Scalemail",
 "Suit","Shirt","Pants","Greaves","Leggings","Watch","Depth Meter","Goggles",
 "Band of","Magic Mirror","Cloud in a Bottle","Hermes Boots","Rocket Boots",
 "Cobalt Shield","Lucky Horseshoe","Balloon","Obsidian Skull","Flipper",
 "Feral Claws","Anklet","Aglet","Shackle","Whoopie Cushion","Sunglasses",
 "Fish Bowl","Robe","Wig","Gold Crown","Jungle Rose","Nature's Gift",
 "Guide Voodoo Doll","Diving Helmet","Shadow Orb"]
BLOCOS = ["Block","Brick","Wall","Platform","Wood","Glass","Torch","Candle",
 "Lantern","Chandelier","Spike","Cobweb","Cactus","Mudstone"]
MOVEIS = ["Table","Chair","Door","Chest","Furnace","Anvil","Work Bench","Statue",
 "Piggy Bank","Bed","Loom","Piano","Dresser","Bench","Bathtub","Banner",
 "Lamp Post","Barrel","Cooking Pot","Safe","Trash Can","Candelabra","Vase",
 "Bookcase","Throne","Toilet","Clock","Sawmill","Hellforge","Clay Pot",
 "Sign","Tombstone","Keg"]

CAT_EXC = {  # correcoes pontuais (substring engana: Bowl contem Bow etc.)
 "Musket Ball":("Armas",999),"Fish Bowl":("Equipamentos",1),
 "Bowl":("Diversos",99),"Mug":("Diversos",99),"Book":("Diversos",99),
 "Archaeologist's Jacket":("Equipamentos",1),"War Axe of the Night":("Armas",1),
 "Candle":("Diversos",99),"Water Candle":("Diversos",99),
 "Copper Chandelier":("Diversos",99),"Silver Chandelier":("Diversos",99),
 "Gold Chandelier":("Diversos",99),"Chain Lantern":("Diversos",99),
 "Chinese Lantern":("Diversos",99),"Skull Lantern":("Diversos",99),
 "Lamp Post":("Diversos",99),"Empty Bucket":("Ferramentas",99),
 "Shadow Key":("Diversos",1),"Cobweb":("Material",999),
}
def classificar(nome):
    """Retorna (categoria, maxStack, confianca_max). Regra geral old-gen/3DS."""
    if nome in CAT_EXC: return CAT_EXC[nome][0], CAT_EXC[nome][1], "media"
    if nome in MAX_EXC: 
        cat = "Diversos"
        if "Potion" in nome: cat="Pocoes"
        if "Coin" in nome: cat="Diversos"
        return cat, MAX_EXC[nome][0], "media"
    if "Potion" in nome or nome in ("Ale","Bowl of Soup"): return "Pocoes",30,"alta"
    if any(k in nome for k in FERRAMENTAS): return "Ferramentas",1,"alta"
    if any(k in nome for k in ARMAS): return "Armas",1,"alta"
    if "Arrow" in nome or "Bullet" in nome or "Shot" in nome or nome in (
        "Shuriken","Throwing Knife","Poisoned Knife","Spiky Ball","Seed",
        "Fallen Star","Star","Glowstick","Sticky Glowstick"): return "Armas",999,"media"
    if any(k in nome for k in EQUIP): return "Equipamentos",1,"alta"
    if any(k in nome for k in MOVEIS): return "Diversos",99,"media"
    if any(k in nome for k in BLOCOS): return "Blocos",999,"alta"
    if any(k in nome for k in ["Ore","Bar","Gel","Lens","Bone","Feather","Silk",
        "Thread","Leather","Seeds","Powder","Chunk","Tooth","Scale","Hook",
        "Chain","Stinger","Vine","Coral","Spores","Cloth","Mandible","Fin",
        "Sapphire","Ruby","Emerald","Topaz","Amethyst","Diamond","Mushroom",
        "Sunflower","Daybloom","Moonglow","Blinkroot","Deathweed","Waterleaf",
        "Fireblossom","Acorn","Bottle","Book","Goldfish","Heart","Key",
        "Illegal Gun Parts","Black Lens","Meteorite","Hellstone","Obsidian",
        "Bottled Water","Holy Water","Unholy Water","Mug","Bowl"]):
        return "Material",999,"media"
    return "Diversos",99,"baixa"

def ascii_fold(s):
    return unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode()

def montar():
    assert len(EN)==363, len(EN)
    assert len(PT200)==200, len(PT200)
    assert len(NEG)==48, len(NEG)
    linhas=[]
    for i,nome in enumerate(NEG):
        cat,mx,conf = classificar(nome)
        linhas.append(dict(id=-48+i,nome_en=nome,nome_interno=interno(nome),
            nome_pt=NEG_PT.get(nome,""),categoria=cat,max_stack=mx,
            disp="sim_3ds_provavel",vitrine=0,fonte="guia_steam_item_ids",
            confianca="media",
            obs="ferramenta de minerio alternativo (1.2); ID negativo e do PC, mapeamento p/ save 3DS nao confirmado"))
    for i,nome in enumerate(EN,1):
        cat,mx,conf = classificar(nome)
        obs = MAX_EXC.get(nome,("",""))[1]
        if i==69: obs=(obs+" ID aparece como ** na wiki pt; 69 confirmado na wiki en").strip()
        if nome=="Chain": obs="wiki en atual diz Chain (antes Iron Chain)"
        linhas.append(dict(id=i,nome_en=nome,nome_interno=interno(nome),
            nome_pt=PT200[i-1] if i<=200 else "",categoria=cat,max_stack=mx,
            disp="sim_3ds",vitrine=0,
            fonte="wiki_en_item_ids"+("+wiki_pt_ids" if i<=200 else ""),
            confianca="alta" if i<=200 else "media",
            obs=obs or ("nome pt nao confirmado (wiki pt trunca em 200)" if i>200 else "")))
    for (id_,en,inn,pt,cat,mx,disp,vit,fonte,conf,obs) in EXTRAS:
        linhas.append(dict(id=id_,nome_en=en,nome_interno=inn,nome_pt=pt,
            categoria=cat,max_stack=mx,disp=disp,vitrine=vit,fonte=fonte,
            confianca=conf,obs=obs))
    for n,l in enumerate(linhas,1):
        l["indice"]=n
        l["sprite"]="sprites/%04d.png"%n
        # escrita em save ainda nao existe: nada e injetavel confirmado
        l["injetavel"]=0
    # validacao
    ids=[l["id"] for l in linhas]
    assert len(ids)==len(set(ids)), "IDs duplicados"
    assert all(l["max_stack"]>0 for l in linhas)
    assert len(set(l["nome_interno"] for l in linhas))==len(linhas), "internos duplicados"
    return linhas

# ---------- icones originais 32x32 (redesenho 2026-12-11) ----------
# Desenho NOSSO, item a item: silhueta caracteristica + cor do material/
# item + detalhe marcante, para reconhecer na grade (~36px) e no painel
# (96px, nearest). NENHUM sprite oficial foi copiado/extraido.
# Contorno escuro consistente p/ legibilidade no fundo roxo da grade.
# Item de vitrine (Zenith/Snowfall): icone igual aos demais, sem moldura
# nem texto assado; o contorno vermelho e da UI.
import math
OUT=(24,17,36)            # contorno
MADEIRA=(146,98,54); MADEIRA_ESC=(104,66,34); COURO=(110,72,42)
PEDRA=(128,126,134); PEDRA_ESC=(92,90,100); OSSO=(238,232,214)
OURO=(242,196,62); FERRO=(152,154,164)

# cor caracteristica: primeiro frases especificas, depois material
CORES_MATERIAL=[("Soul of Blight",(140,235,165)),("Zenith",(190,150,255)),
 ("Snowfall",(232,244,255)),("Platinum",(198,216,232)),("Tungsten",(138,158,140)),
 ("Lead",(104,112,134)),("Tin",(192,182,158)),("Copper",(196,116,56)),
 ("Iron",(152,154,164)),("Silver",(208,214,224)),("Golden",(242,196,62)),
 ("Gold",(242,196,62)),("Demonite",(122,86,176)),("Nightmare",(122,86,176)),
 ("The Breaker",(122,86,176)),("Light's Bane",(150,96,210)),
 ("War Axe of the Night",(110,80,165)),("Meteor",(186,96,66)),
 ("Molten",(238,112,38)),("Hellstone",(206,84,48)),("Hellforge",(90,60,70)),
 ("Obsidian",(52,44,78)),("Shadow",(96,72,150)),("Ebonstone",(100,82,128)),
 ("Necro",(168,158,132)),("Jungle",(74,168,84)),("Cobalt",(62,96,216)),
 ("Cactus",(66,162,80)),("Glass",(188,226,238)),("Sand",(228,206,148)),
 ("Clay",(182,132,108)),("Ash",(112,106,108)),("Mud",(122,90,62)),
 ("Dirt",(146,98,60)),("Stone",(136,136,142)),("Wooden",(160,112,64)),
 ("Wood",(160,112,64)),("Gray",(142,142,148)),("Red",(208,66,66)),
 ("Blue",(78,122,226)),("Green",(78,192,100)),("Pink",(242,150,192)),
 ("Yellow",(248,216,78)),("Purple",(168,94,216)),("White",(242,242,244)),
 ("Black",(64,64,76)),("Sapphire",(58,98,232)),("Ruby",(224,48,72)),
 ("Emerald",(46,202,120)),("Topaz",(244,182,66)),("Amethyst",(176,102,224)),
 ("Diamond",(202,242,248)),("Gel",(92,174,246)),("Heart",(238,78,98)),
 ("Life",(238,78,98)),("Mana",(92,142,252)),("Fallen Star",(252,222,108)),
 ("Star",(252,222,108)),("Zapinator",(110,242,158)),("Egg",(248,238,214)),
 ("Bone",(238,232,214)),("Feather",(242,242,246)),("Mushroom",(204,92,80)),
 ("Glowing",(112,224,234)),("Vile",(150,84,190)),("Corrupt",(150,84,190)),
 ("Grass",(92,186,92)),("Sunflower",(250,204,60)),("Daybloom",(250,214,84)),
 ("Moonglow",(110,170,250)),("Blinkroot",(246,140,190)),
 ("Deathweed",(150,90,200)),("Waterleaf",(90,180,220)),
 ("Fireblossom",(250,140,60)),("Blade of Grass",(96,204,96)),
 ("Muramasa",(96,150,235)),("Night's Edge",(88,64,140)),
 ("Volcano",(244,120,44)),("Starfury",(250,216,96)),("Flamarang",(246,132,52)),
 ("Sunfury",(250,176,64)),("Blue Moon",(96,140,240)),("Ball O' Hurt",(150,96,200)),
 ("Thorn",(96,190,96)),("Aqua",(70,170,235)),("Flower of Fire",(248,120,50)),
 ("Magic Missile",(190,110,240)),("Flamelash",(248,140,56)),
 ("Demon Scythe",(140,90,210)),("Dark Lance",(96,70,160)),
 ("Minishark",(140,168,190)),("Space Gun",(110,220,235)),
 ("Phoenix",(248,140,56)),("Sandgun",(216,190,130)),("Harpoon",(170,176,186)),
 ("Demon Bow",(146,96,205)),("Musket Ball",(150,154,164)),("Musket",(150,154,164)),
 ("Flintlock",(178,156,132)),("Handgun",(162,168,180)),("Enchanted",(120,200,240)),("Hero's",(92,186,92)),("Plumber's",(214,64,58)),
 ("Ninja",(70,74,96)),("Tuxedo",(52,52,66)),("Robot",(170,178,190)),
 ("Archaeologist's",(196,168,116)),("Familiar",(150,120,190)),
 ("Wizard",(86,96,210)),("Summer",(244,222,150)),("Bunny",(246,190,210)),
 ("Mime",(240,240,242)),("The Doctor's",(120,140,180)),("Robe",(96,84,180)),
 ("Hermes",(220,170,90)),("Rocket",(190,120,90)),("Lucky Horseshoe",(210,170,80)),
 ("Balloon",(232,64,72)),("Cloud",(240,246,252)),("Magic Mirror",(170,210,240)),
 ("Band of Regeneration",(120,220,140)),("Band of Starpower",(120,170,250)),
 ("Feral",(190,150,110)),("Anklet",(140,220,220)),("Whoopie",(246,150,190)),
 ("Nature's Gift",(246,150,190)),("Jungle Rose",(240,110,160)),
 ("Guide Voodoo",(196,150,110)),("Diving",(196,150,80)),("Mining",(240,200,90)),
 ("Depth Meter",(170,176,186)),("Goggles",(150,200,230)),
 ("Sunglasses",(50,50,62)),("Fish Bowl",(188,226,238)),("Aglet",(210,170,90)),
 ("Shackle",(150,154,164)),("Flipper",(80,190,220)),("Cobalt Shield",(62,96,216))]
PALETA_HASH=[(226,110,90),(240,180,80),(120,210,120),(90,190,220),
 (150,130,240),(240,140,190),(110,220,190),(220,200,110)]
def cor_de(linha):
    nome=linha["nome_en"]
    for k,c in CORES_MATERIAL:
        if k in nome: return c
    h=int(hashlib.sha256(linha["nome_interno"].encode()).hexdigest()[:6],16)
    return PALETA_HASH[h%len(PALETA_HASH)]
def escurece(c,f=0.58): return tuple(int(x*f) for x in c)
def clareia(c,f=1.32): return tuple(min(255,int(x*f)) for x in c)
def mistura(a,b,t=0.5): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

# cor do liquido de cada pocao (reconhecimento pela cor, como no jogo)
COR_POCAO={"Lesser Healing Potion":(232,72,84),"Healing Potion":(220,44,62),
 "Lesser Mana Potion":(84,140,250),"Mana Potion":(62,110,245),
 "Mana Regeneration Potion":(110,110,250),"Magic Power Potion":(170,84,235),
 "Lesser Restoration Potion":(240,130,180),"Restoration Potion":(225,90,165),
 "Obsidian Skin Potion":(66,52,96),"Regeneration Potion":(246,120,150),
 "Swiftness Potion":(90,220,200),"Gills Potion":(60,190,200),
 "Ironskin Potion":(150,156,168),"Featherfall Potion":(190,225,250),
 "Spelunker Potion":(250,205,70),"Invisibility Potion":(205,215,230),
 "Shine Potion":(252,228,110),"Night Owl Potion":(70,90,190),
 "Battle Potion":(235,110,60),"Thorns Potion":(84,190,90),
 "Water Walking Potion":(80,170,245),"Archery Potion":(200,140,80),
 "Hunter Potion":(110,200,110),"Gravitation Potion":(150,110,235)}

def icone(linha):
    img=Image.new("RGBA",(32,32),(0,0,0,0)); d=ImageDraw.Draw(img)
    nome=linha["nome_en"]; cat=linha["categoria"]
    c=COR_POCAO.get(nome) or cor_de(linha)
    dark=escurece(c); light=clareia(c); pale=mistura(c,(255,255,255),0.55)
    def P(p,fill,cont=True):
        d.polygon(p,fill=fill+(255,),outline=(OUT+(255,)) if cont else None)
    def R(b,fill,cont=True):
        d.rectangle(b,fill=fill+(255,),outline=(OUT+(255,)) if cont else None)
    def E(b,fill,cont=True):
        d.ellipse(b,fill=fill+(255,),outline=(OUT+(255,)) if cont else None)
    def L(p,fill,w=2): d.line(p,fill=fill+(255,),width=w,joint="curve")
    def pt(x,y,fill): d.point((x,y),fill=fill+(255,))
    def px(b,fill): d.rectangle(b,fill=fill+(255,))
    def circ(cx,cy,r,fill,cont=True): E([cx-r,cy-r,cx+r,cy+r],fill,cont)
    def estrela(cx,cy,r,fill,ri=None):
        ri=ri or max(2,int(r*0.45)); pts=[]
        for i in range(10):
            ang=-math.pi/2+i*math.pi/5; rad=r if i%2==0 else ri
            pts.append((cx+rad*math.cos(ang),cy+rad*math.sin(ang)))
        P(pts,fill)
    def coracao(cx,cy,s,fill):
        E([cx-s,cy-s,cx,cy],fill); E([cx,cy-s,cx+s,cy],fill)
        P([(cx-s+1,cy-2),(cx+s-1,cy-2),(cx,cy+s+2)],fill)
        circ(cx-int(s*0.45),cy-int(s*0.45),2,(255,255,255),False)
    def chama(cx,cy,s,ext=(248,140,44),int_=(252,222,110)):
        P([(cx,cy-s),(cx+s*0.7,cy+s*0.3),(cx+s*0.45,cy+s),
           (cx-s*0.45,cy+s),(cx-s*0.7,cy+s*0.3)],ext)
        P([(cx,cy-s*0.35),(cx+s*0.35,cy+s*0.45),(cx,cy+s*0.9),
           (cx-s*0.35,cy+s*0.45)],int_)
    def brilho(x,y,cor=(255,255,255)):
        L([(x-2,y),(x+2,y)],cor,1); L([(x,y-2),(x,y+2)],cor,1); pt(x,y,cor)
    def cabo(x1,y1,x2,y2,w=4,cor=MADEIRA):
        L([(x1,y1),(x2,y2)],OUT,w+2); L([(x1,y1),(x2,y2)],cor,w)
        L([(x1,y1),(x2,y2)],clareia(cor),1)
    # ---- formas reutilizaveis ----
    def espada(cor_lamina=None,curta=False,curva=False,serrilha=False):
        cor_lamina=cor_lamina or c; tip=(27,4) if not curta else (24,7)
        base=(13,18) if not curta else (12,19)
        if curva:  # katana: lamina arqueada
            P([(27,5),(26,10),(18,18),(13,20),(12,16),(19,11),(24,6)],cor_lamina)
            L([(24,7),(18,13),(14,17)],pale,1)
        elif serrilha:
            P([tip,(24,9),(25,11),(21,13),(22,15),(17,18),(13,20),(11,16),(18,9)],cor_lamina)
            L([(24,7),(15,17)],clareia(cor_lamina),1)
        else:
            P([tip,(25,10),(15,20),(11,16),(20,7)],cor_lamina)
            L([(24,7),(14,17)],pale,1)          # fio/brilho
            L([(21,9),(13,17)],escurece(cor_lamina),1)  # sulco
        L([(9,15),(16,22)],OUT,5); L([(9,15),(16,22)],OURO if nome!="Wooden Sword" else MADEIRA_ESC,3)  # guarda
        cabo(11,20,6,26,4,COURO); circ(5,27,2,OURO if nome!="Wooden Sword" else MADEIRA_ESC)
    def arco(cor=None,chamas=False,chifres=False):
        cor=cor or c
        L([(21,4),(13,8),(9,16),(13,24),(21,28)],OUT,6)
        L([(21,4),(13,8),(9,16),(13,24),(21,28)],cor,4)
        L([(19,6),(12,10),(10,16)],clareia(cor),1)
        L([(21,4),(21,28)],(240,240,235),1)      # corda
        L([(21,16),(9,16)],MADEIRA,2)            # flecha encaixada
        P([(8,16),(12,13),(12,19)],FERRO)
        if chifres:
            P([(21,4),(26,2),(23,8)],dark); P([(21,28),(26,30),(23,24)],dark)
        if chamas: chama(20,5,4); chama(20,27,4)
    def flecha(cor_ponta=None,cor_pena=None,fogo=False):
        L([(7,25),(23,9)],OUT,5); L([(7,25),(23,9)],MADEIRA,3)
        P([(28,3),(25,12),(18,13)],cor_ponta or FERRO)
        P([(7,25),(5,18),(12,21)],cor_pena or (240,240,240))
        P([(7,25),(13,27),(10,20)],escurece(cor_pena or (240,240,240)))
        if fogo: chama(25,7,5)
    def picareta(cor=None):
        cor=cor or c; cabo(9,27,17,7,4)
        P([(4,13),(8,6),(17,3),(27,6),(28,11),(22,9),(16,7),(10,10),(6,16)],cor)
        L([(9,8),(17,5),(24,7)],clareia(cor),2)
        P([(4,13),(6,16),(9,11)],escurece(cor)); P([(28,11),(24,13),(22,9)],escurece(cor))
    def machado(cor=None,grande=False):
        cor=cor or c; cabo(8,28,17,8,4)
        s=2 if grande else 0
        P([(15,4-s),(25,3-s),(28,8),(25,16),(18,15),(15,10)],cor)
        P([(25,3-s),(28,8),(25,16),(23,13),(24,7)],clareia(cor))  # fio
        L([(16,7),(16,14)],escurece(cor),2)
    def martelo(cor=None,grande=False):
        cor=cor or c; cabo(9,28,19,13,4)
        b=[13,3,29,15] if grande else [14,4,29,14]
        R(b,cor); R([b[0],b[1],b[0]+4,b[3]],clareia(cor)); R([b[2]-4,b[1],b[2],b[3]],dark)
        L([(b[0]+5,b[1]+2),(b[2]-5,b[1]+2)],pale,1)
    def cajado(cor_orbe=None,cor_cabo=MADEIRA):
        cabo(9,28,20,12,4,cor_cabo)
        circ(22,9,7,cor_orbe or c); circ(20,7,3,pale,False); brilho(25,5)
        L([(16,14),(19,16)],OURO,2)
    def arma_fogo(cor=None,longa=False,canhao=False):
        cor=cor or c
        if canhao:
            P([(6,20),(22,10),(27,13),(12,25)],cor); E([20,8,29,17],dark)
            E([23,11,27,15],(30,26,40)); R([8,23,14,27],MADEIRA_ESC)
            circ(10,27,3,MADEIRA_ESC)
        elif longa:  # mosquete: cano longo + coronha de madeira
            L([(28,7),(13,14)],OUT,6); L([(28,7),(13,14)],cor,4)
            P([(14,12),(7,16),(4,25),(10,26),(15,18)],MADEIRA)
            L([(21,11),(20,15)],dark,2); circ(28,7,2,dark)
        else:       # pistola de perfil, cano p/ direita
            R([8,10,27,15],cor); R([24,11,28,14],dark)
            P([(10,15),(16,15),(14,26),(8,26)],MADEIRA_ESC)
            L([(17,15),(18,19),(21,19)],dark,2)  # gatilho
            L([(10,12),(24,12)],pale,1); px([12,8,14,10],dark)
    def bloco(cor=None,textura="pontos"):
        cor=cor or c; R([5,5,27,27],cor)
        R([5,5,27,8],clareia(cor),False); L([(5,5),(27,5)],OUT,1)
        R([5,24,27,27],escurece(cor),False)
        h=int(hashlib.sha256(linha["nome_interno"].encode()).hexdigest()[:6],16)
        if textura=="pontos":
            for i in range(7):
                x=7+(h>>(i*3))%19; y=11+(h>>(i*2+1))%14
                px([x,y,x+2,y+1],escurece(cor) if i%2 else clareia(cor))
        elif textura=="rachadura":
            L([(9,10),(14,16),(12,22)],escurece(cor),1)
            L([(22,9),(19,15),(23,21)],escurece(cor),1)
        elif textura=="veios":
            L([(7,20),(14,13),(20,16),(26,10)],clareia(cor),2)
            L([(8,25),(16,19),(25,22)],escurece(cor),1)
    def tijolos(cor=None,parede=False):
        cor=cor or c
        if parede: cor=mistura(cor,(40,32,60),0.35)
        R([5,5,27,27],cor)
        arg=mistura(cor,(255,255,255),0.4) if not parede else clareia(cor,1.55)
        for y in (12,19,26): L([(5,y),(27,y)],arg,2)
        for (x,y) in [(13,5),(21,12),(11,19),(20,19)]:
            L([(x,y),(x,y+7)],arg,2)
        if parede: R([8,8,24,24],cor,False)
        L([(5,5),(27,5)],clareia(cor),2)
    def parede(cor=None):
        cor=mistura(cor or c,(40,32,60),0.25); R([5,5,27,27],cor)
        R([8,8,24,24],mistura(cor,(255,255,255),0.16),False)
        for x in (13,18): L([(x,8),(x,24)],escurece(cor),2)
        L([(8,16),(24,16)],escurece(cor),2)
    def frasco(cor_liq=None,pequeno=False,gema=False):
        cor_liq=cor_liq or c; topo=8 if pequeno else 6
        R([13,topo-3,19,topo+1],(196,156,104))          # rolha
        R([13,topo+1,19,topo+5],(210,232,242))          # gargalo vidro
        P([(13,topo+5),(19,topo+5),(25,19),(24,27),(8,27),(7,19)],(198,224,240))
        P([(11,14),(21,14),(23,26),(9,26)],cor_liq)     # liquido
        L([(11,14),(21,14)],clareia(cor_liq),2)
        circ(20,24,1,pale,False)
        L([(10,12),(9,20)],(255,255,255),2)             # brilho vidro
        if gema: P([(16,19),(20,23),(16,26),(12,23)],pale)
    def elmo(cor=None):
        cor=cor or c
        P([(7,24),(7,15),(11,7),(16,5),(21,7),(25,15),(25,24)],cor)
        R([6,23,26,26],escurece(cor))
        L([(16,6),(16,22)],clareia(cor),3)              # crista central
        R([11,16,21,18],(34,30,46))                     # visor
        L([(16,18),(16,23)],escurece(cor),3)
        L([(9,11),(13,8)],pale,2)
    def peitoral(cor=None,armadura=True):
        cor=cor or c
        P([(12,5),(20,5),(27,11),(23,15),(23,27),(9,27),(9,15),(5,11)],cor)
        if armadura:
            L([(16,8),(16,26)],escurece(cor),1)
            L([(10,15),(22,15)],escurece(cor),1); L([(10,20),(22,20)],escurece(cor),1)
            circ(16,11,1,pale,False)
        else:
            P([(13,5),(19,5),(16,11)],pale)             # gola
            L([(16,11),(16,26)],escurece(cor),1)
            px([14,15,15,16],dark); px([14,19,15,20],dark)
    def calca(cor=None,greva=False):
        cor=cor or c
        P([(9,5),(23,5),(24,27),(18,27),(16,14),(14,27),(8,27)],cor)
        R([9,5,23,8],escurece(cor),False); L([(9,5),(23,5)],OUT,1)
        if greva:
            circ(12,17,3,clareia(cor)); circ(20,17,3,clareia(cor))
            L([(9,23),(14,23)],dark,2); L([(18,23),(23,23)],dark,2)
        else:
            L([(11,10),(14,13)],dark,1); L([(21,10),(18,13)],dark,1)
    def flor(cor_petala=None,centro=(250,220,110),petalas=6):
        cor_petala=cor_petala or c
        L([(16,28),(16,17)],(66,160,80),3)
        P([(16,23),(9,20),(10,26)],(66,160,80)); P([(16,25),(23,22),(22,28)],(84,186,96))
        for i in range(petalas):
            a=i*2*math.pi/petalas
            circ(int(16+6*math.cos(a)),int(11+6*math.sin(a)),4,cor_petala)
        circ(16,11,4,centro)
    def cogumelo(cor_chapeu=None):
        cor_chapeu=cor_chapeu or c
        P([(12,16),(20,16),(21,27),(11,27)],(240,232,214))
        P([(4,16),(7,7),(16,4),(25,7),(28,16)],cor_chapeu)
        circ(11,10,2,(255,255,255),False); circ(20,9,2,(255,255,255),False)
        circ(16,13,1,(255,255,255),False)
    def bau(cor=None):
        cor=cor or c
        P([(5,14),(8,8),(24,8),(27,14)],clareia(cor))
        R([5,14,27,26],cor)
        for x in (8,22): L([(x,9),(x,26)],escurece(cor),3)
        R([14,13,18,19],OURO); circ(16,16,1,OUT,False)
        L([(5,14),(27,14)],OUT,2)
    def cadeira_mesa(tipo,cor=MADEIRA):
        if tipo=="mesa":
            R([4,12,28,15],cor); L([(5,13),(27,13)],clareia(cor),1)
            R([6,15,9,27],escurece(cor)); R([23,15,26,27],escurece(cor))
            R([6,21,26,23],escurece(cor),False)
        elif tipo=="cadeira":
            R([10,4,13,18],cor); R([19,4,22,18],cor)
            R([10,7,22,10],clareia(cor)); R([10,12,22,15],cor)
            R([8,18,24,21],cor); R([9,21,12,28],escurece(cor)); R([20,21,23,28],escurece(cor))
        else:  # banco comprido
            R([4,15,28,18],cor); R([6,18,9,27],escurece(cor)); R([23,18,26,27],escurece(cor))
    def vela(x=16,topo=13,cor=(246,240,226)):
        chama(x,topo-4,4); R([x-4,topo,x+4,27],cor)
        L([(x-4,topo+3),(x+4,topo+3)],escurece(cor),1)
        px([x-2,topo+5,x-1,topo+10],(255,255,255))
    def lanterna(cor_vidro=(252,222,130)):
        L([(16,3),(16,7)],FERRO,2); R([11,7,21,10],FERRO)
        R([10,10,22,24],cor_vidro); chama(16,17,4)
        R([11,24,21,27],FERRO); L([(13,10),(13,24)],dark,1); L([(19,10),(19,24)],dark,1)
    # ================= DESPACHO POR ITEM =================
    n=nome
    # ---- especiais / vitrine / invocacao ----
    if n=="Zenith":  # lamina arco-iris com brilho (icone normal, sem moldura)
        cores=[(240,90,90),(250,170,70),(250,230,100),(110,220,120),(90,180,250),(180,120,250)]
        for i,cor in enumerate(cores):
            x1,y1=12+i*2,19-i*2; L([(x1,y1),(x1+5,y1-5)],cor,4)
        P([(27,3),(25,9),(21,8)],(255,255,255))
        L([(9,15),(16,22)],OURO,3); cabo(11,20,6,26,4,(90,60,140)); circ(5,27,2,OURO)
        brilho(24,12); brilho(15,6,(250,230,150))
    elif n=="Snowfall Block":
        bloco((228,242,252),"pontos")
        for (x,y) in [(11,12),(21,15),(14,21),(23,23)]:
            L([(x-2,y),(x+2,y)],(140,190,235),1); L([(x,y-2),(x,y+2)],(140,190,235),1)
    elif n=="Suspicious Looking Eye":  # olho do Eye of Cthulhu
        E([4,8,28,25],(246,240,238))
        for (x1,y1,x2,y2) in [(6,12,12,15),(6,21,12,19),(26,12,20,15),(26,21,20,19)]:
            L([(x1,y1),(x2,y2)],(220,90,90),1)
        circ(16,16,7,(190,60,70)); circ(16,16,4,(70,30,50)); circ(14,13,2,(255,255,255),False)
    elif n=="Worm Food":
        circ(16,18,9,(196,120,130)); circ(13,14,3,(230,170,175),False)
        for i in range(4): circ(10+i*4,10-(i%2)*2,3,(150,190,110))
        circ(22,8,2,(60,60,60),False)
    elif n=="Cursed Stuffing":  # assado com osso
        E([5,13,27,27],(196,130,76)); E([9,15,20,22],(224,166,104),False)
        L([(21,14),(27,7)],OSSO,4); circ(28,6,3,OSSO); circ(25,5,2,OSSO)
        chama(10,10,3,(150,220,150),(220,255,220))
    elif n=="Goblin Battle Standard":
        cabo(10,29,10,4,3,MADEIRA_ESC)
        P([(10,5),(27,8),(24,15),(27,20),(10,20)],(120,170,90))
        circ(18,13,5,(240,240,235)); circ(16,12,1,OUT,False); circ(20,12,1,OUT,False)
        L([(15,17),(21,17)],OUT,1)
    elif n=="Guide Voodoo Doll":
        circ(16,8,5,(232,196,160)); L([(16,13),(16,22)],(120,90,160),5)
        L([(10,16),(22,16)],(232,196,160),3); L([(16,22),(11,28)],(80,70,110),3)
        L([(16,22),(21,28)],(80,70,110),3); L([(20,14),(26,8)],FERRO,2); circ(27,7,2,(220,60,60))
    elif n=="Soul of Blight":  # alma: chama espectral verde
        chama(16,16,11,(120,230,160),(225,255,235))
        circ(13,15,2,(40,90,60),False); circ(19,15,2,(40,90,60),False)
        brilho(7,8,(170,250,200)); brilho(25,10,(170,250,200))
    # ---- pocoes e comida ----
    elif "Potion" in n:
        frasco(c,pequeno=n.startswith("Lesser"))
        # simbolo marcante por efeito (pequeno, sobre o liquido)
        if "Healing" in n or "Regeneration" in n:
            R([12,20,20,22],(255,255,255),False); R([15,17,17,25],(255,255,255),False)
        elif "Mana" in n: estrela(16,22,4,(255,255,255))
        elif "Restoration" in n: coracao(16,21,3,(255,255,255))
        elif "Swiftness" in n:
            L([(11,20),(20,20)],(255,255,255),2); L([(13,23),(22,23)],(255,255,255),2)
        elif "Gills" in n:
            for x in (13,16,19): circ(x,22,1,(255,255,255),False)
        elif "Ironskin" in n:
            P([(16,19),(20,20),(19,25),(16,26),(13,25),(12,20)],(240,244,250))
        elif "Featherfall" in n:
            P([(19,18),(21,24),(14,25),(13,20)],(255,255,255)); L([(14,24),(20,19)],c,1)
        elif "Spelunker" in n: brilho(16,22,(255,255,255))
        elif "Shine" in n or "Night Owl" in n:
            circ(16,22,3,(255,255,255),False)
            if "Night" in n: circ(18,21,3,c,False)
        elif "Battle" in n:
            L([(13,25),(19,19)],(255,255,255),2); L([(19,25),(13,19)],(255,255,255),2)
        elif "Thorns" in n:
            P([(12,25),(16,18),(20,25)],(230,255,230))
        elif "Water Walking" in n:
            L([(11,21),(14,19),(17,21),(20,19)],(255,255,255),2)
        elif "Archery" in n:
            circ(16,22,4,(255,255,255),False); circ(16,22,2,(220,70,70),False)
        elif "Hunter" in n:
            E([11,19,21,25],(255,255,255)); circ(16,22,2,OUT,False)
        elif "Gravitation" in n:
            L([(16,25),(16,19)],(255,255,255),2); P([(13,21),(16,18),(19,21)],(255,255,255))
        elif "Obsidian" in n: chama(16,22,3,(250,150,70),(252,230,160))
        elif "Invisibility" in n:
            E([12,19,20,25],(255,255,255),False)
    elif n=="Ale":
        R([9,11,23,27],(196,140,80)); E([9,9,23,14],(252,246,230))
        circ(13,10,3,(252,246,230)); circ(19,10,3,(252,246,230))
        d.arc([21,14,29,24],start=270,end=90,fill=OUT+(255,),width=3)
        L([(13,16),(13,24)],(240,190,110),2)
    elif n in ("Bowl of Soup","Bowl"):
        P([(5,16),(27,16),(23,26),(9,26)],(150,110,80))
        E([5,13,27,19],(240,180,90) if "Soup" in n else (210,190,170))
        if "Soup" in n:
            circ(13,16,2,(230,110,70),False); circ(19,16,2,(110,190,90),False)
            L([(12,10),(11,6)],(220,230,240),2); L([(20,10),(21,6)],(220,230,240),2)
    elif n=="Mug":
        R([9,10,23,27],(170,120,84)); E([9,8,23,13],(110,72,42))
        d.arc([21,13,29,23],start=270,end=90,fill=OUT+(255,),width=3)
    # ---- moedas / cristais / estrelas / coracao ----
    elif "Coin" in n:
        circ(16,16,11,c); circ(16,16,8,light,False); circ(16,16,8,dark,False)
        circ(16,16,7,c,False); estrela(16,16,5,dark)
        brilho(9,8)
    elif n=="Life Crystal":
        coracao(16,13,10,(232,70,92))
        L([(16,8),(16,24)],(250,150,165),2); L([(9,12),(16,24)],(200,50,74),1)
        L([(23,12),(16,24)],(200,50,74),1); brilho(25,6,(250,180,195))
    elif n=="Mana Crystal":
        estrela(16,16,13,(80,130,250)); estrela(16,16,8,(140,190,252))
        estrela(16,16,4,(225,240,255)); brilho(26,6,(180,215,255))
    elif n in ("Fallen Star","Star"):
        estrela(16,16,12,(252,222,108)); estrela(16,16,7,(252,240,170))
        brilho(6,6,(250,235,170)); brilho(27,24,(250,235,170))
    elif n=="Heart":
        coracao(16,15,9,(238,78,98)); brilho(25,7,(250,180,195))
    # ---- blocos / paredes / construcao ----
    elif n=="Torch" or n=="Tiki Torch":
        if "Tiki" in n:
            R([13,14,19,28],(196,160,96))
            for y in (18,22,26): L([(13,y),(19,y)],MADEIRA_ESC,1)
            circ(14,16,1,OUT,False); circ(18,16,1,OUT,False)
        else:
            cabo(16,28,16,15,5,MADEIRA)
            L([(13,20),(19,20)],MADEIRA_ESC,2)
        chama(16,9,7)
    elif n=="Spike":
        R([4,24,28,28],PEDRA_ESC)
        for x in (7,14,21): P([(x,24),(x+3,8),(x+6,24)],(196,200,210))
        L([(10,12),(10,22)],(255,255,255),1)
    elif n=="Cactus":
        R([13,6,19,28],(66,162,80))
        P([(13,14),(7,14),(7,20),(13,20)],(66,162,80)); P([(19,11),(25,11),(25,18),(19,18)],(66,162,80))
        L([(16,8),(16,26)],(110,205,125),2)
        for (x,y) in [(11,10),(21,15),(15,20),(10,24),(22,24)]: pt(x,y,(250,240,200))
        circ(16,5,3,(246,140,180))
    elif n=="Glass":
        R([6,5,26,27],(188,226,238)); R([9,8,23,24],(215,242,250),False)
        L([(10,23),(20,9)],(255,255,255),3); L([(15,24),(23,13)],(255,255,255),2)
    elif n=="Wood":
        R([5,8,27,25],(170,122,70))
        for y in (13,18,23): L([(5,y),(27,y)],MADEIRA_ESC,1)
        E([8,11,16,20],(196,150,92)); E([10,13,14,18],MADEIRA_ESC,False)
        L([(18,11),(25,11)],clareia(MADEIRA),2)
    elif n=="Wood Platform":
        R([3,13,29,18],(170,122,70)); L([(4,15),(28,15)],clareia(MADEIRA),2)
        for x in (9,16,23): L([(x,13),(x,18)],MADEIRA_ESC,1)
        P([(7,18),(11,18),(7,24)],MADEIRA_ESC); P([(25,18),(21,18),(25,24)],MADEIRA_ESC)
    elif "Brick Wall" in n: tijolos(c,parede=True)
    elif "Brick" in n: tijolos(c)
    elif "Wall" in n: parede(c)
    elif "Block" in n:
        if "Dirt" in n or "Mud" in n or "Sand" in n or "Ash" in n or "Clay" in n:
            bloco(c,"pontos")
        elif "Stone" in n or "Ebonstone" in n: bloco(c,"rachadura")
        else: bloco(c,"pontos")
    # ---- moveis e diversos ----
    elif n=="Wooden Door":
        R([8,3,24,29],(160,112,64)); R([11,6,21,13],MADEIRA_ESC,False)
        R([11,16,21,25],MADEIRA_ESC,False); circ(21,16,2,OURO)
        L([(8,3),(24,3)],clareia(MADEIRA),2)
    elif n=="Wooden Table": cadeira_mesa("mesa")
    elif n=="Wooden Chair": cadeira_mesa("cadeira")
    elif n=="Bench": cadeira_mesa("banco")
    elif "Chest" in n: bau(c if "Gold" in n or "Shadow" in n else (160,112,64))
    elif n=="Furnace" or n=="Hellforge":
        cor=(96,66,76) if "Hell" in n else PEDRA
        P([(7,27),(7,12),(12,6),(20,6),(25,12),(25,27)],cor)
        P([(12,27),(12,18),(16,14),(20,18),(20,27)],(52,40,48))
        chama(16,22,5,(248,120,44) if "Hell" not in n else (220,70,90),
              (252,222,110) if "Hell" not in n else (250,170,120))
        L([(8,12),(24,12)],escurece(cor),2); R([13,3,19,7],escurece(cor))
    elif n=="Iron Anvil":
        P([(5,10),(20,10),(27,13),(20,16),(18,16),(18,21),(22,21),(22,26),(10,26),(10,21),(13,21),(13,16),(5,15)],(150,154,164))
        L([(6,11),(19,11)],(215,220,230),2)
    elif n=="Work Bench":
        R([4,13,28,16],(170,122,70)); R([6,16,9,27],MADEIRA_ESC); R([23,16,26,27],MADEIRA_ESC)
        L([(9,12),(15,6)],FERRO,3); P([(14,4),(19,5),(16,9)],FERRO)  # ferramenta em cima
        R([20,9,25,13],(196,116,56))
    elif n=="Sawmill":
        R([4,20,28,23],(160,112,64)); R([6,23,9,28],MADEIRA_ESC); R([23,23,26,28],MADEIRA_ESC)
        circ(16,14,8,(196,200,210))
        for i in range(8):
            a=i*math.pi/4; L([(16+7*math.cos(a),14+7*math.sin(a)),
                              (16+10*math.cos(a),14+10*math.sin(a))],(196,200,210),3)
        circ(16,14,2,OUT,False)
    elif n=="Angel Statue":
        R([9,25,23,28],PEDRA_ESC)
        P([(13,25),(13,14),(16,10),(19,14),(19,25)],(216,220,228))
        circ(16,8,4,(240,226,190))
        P([(13,13),(5,8),(6,17),(13,18)],(240,244,250))   # asas
        P([(19,13),(27,8),(26,17),(19,18)],(240,244,250))
    elif n=="Armor Statue":
        R([9,25,23,28],PEDRA_ESC); elmo(PEDRA)
        R([11,25,21,27],PEDRA,False)
    elif n=="Piggy Bank":
        E([5,11,25,26],(246,170,190)); circ(24,17,5,(246,170,190))
        circ(25,16,1,OUT,False); E([22,15,27,20],(240,140,170))
        P([(9,12),(12,7),(15,12)],(246,170,190))
        L([(12,10),(20,10)],OUT,2); circ(16,7,3,OURO)    # moeda entrando
        R([9,25,12,28],(230,140,165)); R([19,25,22,28],(230,140,165))
    elif n=="Candle" or n=="Water Candle":
        if "Water" in n:
            R([8,10,24,28],(150,205,240)); R([10,13,22,26],(100,180,235),False)
            vela(16,16)
        else:
            R([8,26,24,28],OURO); vela(16,11)
    elif "Chandelier" in n:
        L([(16,2),(16,8)],FERRO,2); circ(16,12,3,c)
        for x in (7,16,25):
            L([(16,12),(x,16)],c,2); vela(x,10)
        R([6,24,26,26],dark,False)
    elif n=="Candelabra":
        R([11,26,21,28],OURO); L([(16,26),(16,16)],OURO,3)
        L([(8,20),(16,16),(24,20)],OURO,2)
        vela(8,13); vela(16,10); vela(24,13)
    elif n=="Chain Lantern" or n=="Chinese Lantern" or n=="Skull Lantern" or n=="Lamp Post":
        if n=="Lamp Post":
            L([(16,28),(16,10)],(70,66,80),4); R([11,27,21,29],(70,66,80))
            lanterna()
        elif "Chinese" in n:
            L([(16,2),(16,6)],(160,60,60),2)
            E([7,6,25,24],(228,76,66))
            for x in (11,16,21): d.arc([x-4,6,x+4,24],start=90,end=270,fill=(190,52,48,255),width=1)
            circ(16,15,4,OURO,False); L([(16,24),(16,29)],OURO,2)
        elif "Skull" in n:
            L([(16,2),(16,6)],FERRO,2)
            E([8,6,24,21],OSSO); R([12,19,20,25],OSSO)
            circ(12,14,3,(252,200,90),False); circ(20,14,3,(252,200,90),False)
            for x in (14,16,18): L([(x,21),(x,24)],OUT,1)
        else:
            for y in (3,6): circ(16,y,2,FERRO,False)
            lanterna()
    elif n=="Book":
        P([(9,5),(24,7),(24,27),(9,25)],(140,70,90))
        P([(9,5),(13,7),(13,25),(9,25)],(110,52,72))
        R([15,10,21,17],OURO,False); estrela(18,13,3,(140,70,90))
    elif n=="Bookcase":
        R([6,4,26,28],MADEIRA_ESC)
        for y in (11,18,25):
            R([8,y-6,24,y],(90,60,40),False)
            cores=[(220,90,90),(90,160,230),(110,210,120),(240,200,90),(190,120,230)]
            for i,cor in enumerate(cores): R([9+i*3,y-5,11+i*3,y-1],cor,False)
    elif n in ("Bomb","Sticky Bomb","Grenade","Dynamite"):
        if n=="Dynamite":
            for x in (9,14,19): R([x,12,x+4,28],(220,64,58))
            R([8,17,24,20],(240,220,180),False)
            L([(16,12),(18,7),(22,6)],(120,90,60),2); brilho(24,6,(252,210,110))
        elif n=="Grenade":
            E([9,11,23,28],(96,150,84))
            for y in (16,21): L([(10,y),(22,y)],(70,116,62),2)
            L([(16,11),(16,27)],(70,116,62),1)
            R([13,7,19,11],FERRO); circ(22,7,3,FERRO,False)
        else:
            circ(15,19,9,(52,52,66)); circ(12,15,3,(120,124,140),False)
            R([19,8,24,12],FERRO); L([(22,8),(25,4)],(196,160,100),2)
            brilho(27,4,(252,210,110))
            if "Sticky" in n:
                for (x,y) in [(8,24),(15,27),(22,24)]: circ(x,y,3,(110,220,120))
    elif n=="Sign":
        cabo(16,29,16,16,4,MADEIRA_ESC)
        R([5,5,27,17],(180,132,80)); L([(7,9),(25,9)],MADEIRA_ESC,1)
        L([(7,13),(21,13)],MADEIRA_ESC,1); circ(8,7,1,OUT,False); circ(24,7,1,OUT,False)
    elif n=="Clay Pot":
        P([(9,11),(23,11),(21,27),(11,27)],(196,116,76))
        R([8,8,24,12],(214,138,92)); L([(11,18),(21,18)],(160,88,54),2)
        flor((246,140,180),(250,230,140),5)
    elif n=="Pink Vase":
        P([(13,5),(19,5),(19,10),(24,16),(22,27),(10,27),(8,16),(13,10)],(242,150,192))
        L([(12,14),(11,23)],(255,220,235),2); flor((240,90,130),(250,230,140),5)
    elif n=="Bed":
        R([4,10,8,27],MADEIRA_ESC); R([24,16,28,27],MADEIRA_ESC)
        R([4,19,28,24],(240,240,245)); R([12,19,28,24],(96,130,220),False)
        R([6,15,13,20],(255,255,255)); circ(6,9,2,OURO)
    elif n=="Tombstone":
        P([(9,27),(9,11),(13,6),(19,6),(23,11),(23,27)],(168,170,180))
        L([(12,12),(20,12)],(110,112,124),2); L([(13,16),(19,16)],(110,112,124),2)
        L([(14,20),(18,20)],(110,112,124),2)
        for x in (6,24): L([(x,27),(x-1,23)],(92,186,92),2); L([(x+2,27),(x+3,24)],(92,186,92),2)
    elif n=="Loom":
        R([6,5,9,28],MADEIRA_ESC); R([23,5,26,28],MADEIRA_ESC); R([6,5,26,8],MADEIRA)
        for x in range(11,23,2): L([(x,8),(x,22)],(240,238,230),1)
        R([8,20,24,24],(190,120,170),False); R([6,25,26,28],MADEIRA)
    elif n=="Piano":
        P([(5,8),(24,8),(27,15),(20,18),(20,27),(16,27),(16,19),(8,19),(8,27),(5,27)],(52,46,62))
        R([8,15,24,19],(250,250,250)); 
        for x in range(10,24,2): L([(x,15),(x,18)],OUT,1)
        L([(6,9),(23,9)],(120,110,140),2)
    elif n=="Dresser":
        R([7,9,25,28],(160,112,64)); R([10,4,22,10],(190,220,235))
        for y in (14,20):
            R([10,y,22,y+5],MADEIRA_ESC,False); circ(16,y+2,1,OURO,False)
    elif n=="Bathtub":
        P([(4,14),(28,14),(25,24),(7,24)],(240,244,248))
        R([4,12,28,15],(200,225,240)); E([8,10,16,15],(255,255,255))
        circ(23,11,3,(255,255,255))
        L([(25,12),(25,7),(21,7)],FERRO,3)
        R([8,24,11,28],FERRO); R([21,24,24,28],FERRO)
    elif "Banner" in n:
        cabo(9,29,9,3,3,MADEIRA_ESC); circ(9,3,2,OURO)
        P([(9,5),(25,5),(25,22),(17,18),(9,22)],c)
        estrela(17,12,4,pale)
    elif n=="Barrel" or n=="Keg":
        P([(10,6),(22,6),(25,16),(22,27),(10,27),(7,16)],(160,112,64))
        for y in (11,21): L([(8,y),(24,y)],(110,112,124),3)
        for x in (13,19): L([(x,7),(x,26)],MADEIRA_ESC,1)
        if n=="Keg":
            R([20,19,26,22],FERRO); circ(26,24,2,FERRO)
    elif n=="Cooking Pot":
        P([(7,13),(25,13),(23,26),(9,26)],(70,66,80))
        R([6,10,26,14],(96,92,108)); circ(16,8,3,FERRO)
        L([(11,7),(10,4)],(220,230,240),2); L([(21,7),(22,4)],(220,230,240),2)
        chama(16,28,3)
    elif n=="Safe":
        R([6,6,26,27],(120,126,140)); R([9,9,23,24],(150,156,170),False)
        circ(16,16,5,(90,96,110)); circ(16,16,2,OURO,False)
        for a in range(0,360,60):
            pt(int(16+4*math.cos(math.radians(a))),int(16+4*math.sin(math.radians(a))),(230,235,245))
        R([22,14,24,19],FERRO)
    elif n=="Trash Can":
        P([(9,10),(23,10),(21,28),(11,28)],(150,156,168))
        R([7,7,25,11],(120,126,140)); R([13,4,19,7],(120,126,140))
        for x in (13,16,19): L([(x,13),(x,25)],(110,116,130),1)
    elif n=="Throne":
        R([9,3,23,20],(150,60,80)); P([(9,6),(12,2),(16,6),(20,2),(23,6)],OURO)
        R([7,18,25,22],(180,80,100)); R([8,22,11,28],MADEIRA_ESC); R([21,22,24,28],MADEIRA_ESC)
        circ(16,11,3,OURO,False); R([6,15,9,22],OURO); R([23,15,26,22],OURO)
    elif n=="Toilet":
        R([7,5,17,15],(240,244,248)); R([9,7,13,9],FERRO,False)
        E([12,14,27,21],(240,244,248)); E([15,16,24,20],(170,215,240),False)
        P([(14,20),(22,20),(23,28),(12,28)],(226,232,240))
    elif n=="Grandfather Clock":
        R([10,3,22,29],(130,88,52)); circ(16,10,5,(250,246,230))
        L([(16,10),(16,7)],OUT,1); L([(16,10),(19,11)],OUT,1)
        R([13,17,19,27],(90,60,36),False); L([(16,17),(16,23)],OURO,2); circ(16,25,3,OURO)
    elif n=="Worm":
        for i in range(5):
            circ(6+i*5,20-(i%2)*3,4,(240,160,170) if i%2 else (246,185,195))
        circ(27,16,4,(250,200,208)); circ(28,15,1,OUT,False)
    elif n=="Shadow Key" or n=="Golden Key":
        circ(10,10,6,c)
        for yy in range(32):
            for xx in range(32):
                if (xx-10)**2+(yy-10)**2<9: img.putpixel((xx,yy),(0,0,0,0))
        L([(14,14),(25,25)],c,4); L([(21,21),(25,19)],c,3); L([(24,24),(27,22)],c,3)
        if "Shadow" in n: brilho(24,8,(190,160,250))
    # ---- equipamentos: acessorios ----
    elif "Watch" in n:
        circ(16,18,9,c); circ(16,18,7,(250,248,238),False)
        L([(16,18),(16,13)],OUT,2); L([(16,18),(20,20)],OUT,2); circ(16,18,1,OUT,False)
        R([14,4,18,9],dark); L([(16,4),(16,2)],dark,2)
    elif n=="Depth Meter":
        circ(16,17,10,(170,176,186)); circ(16,17,8,(240,244,248),False)
        for a in (-60,-30,0,30,60):
            L([(16+6*math.sin(math.radians(a)),17-6*math.cos(math.radians(a))),
               (16+7*math.sin(math.radians(a)),17-7*math.cos(math.radians(a)))],OUT,1)
        L([(16,17),(21,12)],(220,70,70),2); circ(16,17,2,OUT,False); R([14,3,18,7],FERRO)
    elif n=="Goggles":
        L([(3,13),(29,13)],COURO,4)
        circ(11,16,6,(150,205,235)); circ(21,16,6,(150,205,235))
        L([(8,13),(13,19)],(255,255,255),2); L([(18,13),(23,19)],(255,255,255),2)
        R([14,14,18,17],COURO)
    elif n=="Sunglasses":
        L([(3,12),(29,12)],OUT,3)
        P([(5,12),(14,12),(13,20),(7,20)],(40,40,54)); P([(18,12),(27,12),(25,20),(19,20)],(40,40,54))
        L([(7,14),(11,18)],(150,200,235),2); L([(20,14),(24,18)],(150,200,235),2)
    elif "Band of" in n:  # anel/pulseira com gema
        circ(16,18,9,OURO); circ(16,18,6,(0,0,0),False)
        for yy in range(32):
            for xx in range(32):
                if (xx-16)**2+(yy-18)**2<36: img.putpixel((xx,yy),(0,0,0,0))
        P([(16,3),(21,9),(16,14),(11,9)],c); brilho(23,6)
    elif n=="Magic Mirror":
        E([9,3,23,21],OURO); E([11,5,21,19],(190,228,250),False)
        L([(13,17),(19,7)],(255,255,255),3); R([14,21,18,28],OURO); circ(16,28,2,OURO)
    elif n=="Cloud in a Bottle":
        R([13,4,19,8],(196,156,104)); P([(12,8),(20,8),(24,15),(23,27),(9,27),(8,15)],(205,230,242))
        circ(13,20,5,(250,252,255)); circ(19,19,5,(250,252,255)); circ(16,16,5,(255,255,255))
    elif n=="Cobalt Shield":
        P([(8,5),(24,5),(24,16),(16,28),(8,16)],(62,96,216))
        P([(11,8),(21,8),(21,15),(16,24),(11,15)],(96,140,240))
        estrela(16,14,4,(220,235,255))
    elif n=="Lucky Horseshoe":
        d.arc([7,5,25,27],start=300,end=240,fill=OUT+(255,),width=7)
        d.arc([7,5,25,27],start=300,end=240,fill=(210,170,80,255),width=5)
        for (x,y) in [(9,12),(10,20),(16,25),(22,20),(23,12)]: circ(x,y,1,OUT,False)
    elif n=="Shiny Red Balloon":
        E([8,3,24,21],(232,64,72)); E([11,6,17,13],(250,140,145),False)
        P([(14,21),(18,21),(16,24)],(190,44,54))
        L([(16,24),(13,27),(17,30)],(240,240,240),1)
    elif n=="Shadow Orb":
        circ(16,14,11,(96,72,150)); circ(12,10,4,(170,140,230),False)
        circ(19,18,3,(60,44,100),False); brilho(25,6,(200,170,255))
        P([(10,26),(22,26),(19,29),(13,29)],PEDRA_ESC)
    elif n=="Obsidian Skull":
        E([7,5,25,21],(52,44,78)); R([11,19,21,26],(52,44,78))
        circ(12,14,3,(240,120,60),False); circ(20,14,3,(240,120,60),False)
        P([(16,16),(14,20),(18,20)],(30,26,46))
        for x in (13,16,19): L([(x,22),(x,25)],(150,140,180),1)
        L([(10,8),(14,6)],(140,130,190),2)
    elif n=="Feral Claws":
        P([(10,27),(10,14),(14,10),(20,11),(22,16),(22,27)],(196,150,110))
        for x in (11,15,19): P([(x,12),(x+2,4),(x+4,12)],(240,240,235))
        L([(10,22),(22,22)],COURO,3)
    elif n=="Anklet of the Wind":
        circ(16,18,9,(140,220,220)); circ(16,18,6,(0,0,0),False)
        for yy in range(32):
            for xx in range(32):
                if (xx-16)**2+(yy-18)**2<36: img.putpixel((xx,yy),(0,0,0,0))
        P([(20,10),(28,5),(27,13),(21,14)],(240,248,255))  # asinha
        L([(21,12),(26,8)],(170,220,235),1)
    elif n=="Whoopie Cushion":
        E([5,13,27,26],(246,150,190)); E([9,15,20,21],(252,190,215),False)
        P([(24,15),(29,11),(28,18)],(240,120,170)); circ(16,20,2,(220,110,160),False)
    elif n=="Shackle":
        d.arc([6,8,24,26],start=60,end=300,fill=OUT+(255,),width=7)
        d.arc([6,8,24,26],start=60,end=300,fill=(150,154,164,255),width=5)
        circ(23,11,4,FERRO); circ(23,11,2,OUT,False)
        for (x,y) in [(27,16),(28,21)]: circ(x,y,3,FERRO,False)
    elif n=="Aglet":
        P([(11,4),(21,4),(19,24),(16,28),(13,24)],(210,170,90))
        L([(14,7),(15,22)],(250,230,170),2); R([11,4,21,8],escurece((210,170,90)))
    elif n=="Jungle Rose" or n=="Nature's Gift":
        flor(c,(250,230,140),5)
    elif "Boots" in n or n=="Flipper":
        if n=="Flipper":
            P([(13,5),(18,5),(20,20),(26,27),(12,27),(11,16)],(80,190,220))
            P([(6,8),(10,8),(11,20),(15,27),(5,27),(4,16)],(62,165,200))
            L([(15,9),(16,24)],(190,240,252),2)
        else:
            P([(10,5),(18,5),(18,19),(26,21),(27,27),(9,27)],c)
            R([9,24,27,27],dark,False); L([(12,8),(12,22)],pale,2)
            L([(11,12),(17,12)],dark,1); L([(11,16),(17,16)],dark,1)
            if "Hermes" in n:
                P([(10,13),(2,7),(4,17),(10,19)],(250,248,240))  # asa
                L([(5,14),(9,16)],(200,210,220),1)
            if "Rocket" in n:
                R([10,19,15,24],FERRO); chama(12,27,4)
    # ---- equipamentos: cabeca ----
    elif n=="Wizard Hat":
        P([(16,2),(22,16),(27,20),(5,20),(11,15)],(86,96,210))
        P([(16,2),(19,9),(13,10)],(110,124,235))
        E([3,19,29,25],(70,80,190)); estrela(16,15,3,(250,230,140))
    elif n=="Top Hat":
        R([10,4,22,20],(52,52,66)); R([10,16,22,20],(200,70,80),False)
        E([4,19,28,25],(52,52,66)); L([(13,6),(13,15)],(120,120,140),2)
    elif n=="Summer Hat":
        P([(11,17),(13,8),(19,8),(21,17)],(244,222,150))
        E([3,16,29,23],(238,210,130)); R([11,14,21,17],(240,150,170),False)
    elif n=="Bunny Hood":
        P([(11,12),(9,2),(14,3),(15,11)],(246,190,210))
        P([(21,12),(23,2),(18,3),(17,11)],(246,190,210))
        P([(12,10),(11,5),(13,6)],(250,150,190),False); P([(20,10),(21,5),(19,6)],(250,150,190),False)
        circ(16,19,9,(246,205,225)); circ(13,18,1,OUT,False); circ(19,18,1,OUT,False)
        circ(16,21,1,(240,120,160),False)
    elif n=="Plumber's Hat" or n=="Hero's Hat" or n=="Red Hat":
        cor=(214,64,58) if "Hero" not in n else (92,186,92)
        P([(7,18),(9,9),(16,6),(23,9),(25,18)],cor)
        E([6,17,27,22],escurece(cor)); circ(16,12,4,(255,255,255),False)
        if "Plumber" in n: L([(14,10),(18,14)],(214,64,58),2)
        if "Hero" in n: P([(23,10),(28,6),(26,14)],(92,186,92))
    elif n=="Archaeologist's Hat":
        P([(8,18),(10,8),(16,5),(22,8),(24,18)],(214,190,140))
        E([4,17,28,23],(196,168,116)); R([9,14,23,17],COURO,False)
    elif n=="Ninja Hood" or n=="Jungle Hat":
        cor=(70,74,96) if "Ninja" in n else (74,168,84)
        P([(7,26),(8,12),(16,5),(24,12),(25,26)],cor)
        R([10,13,22,20],(240,205,175))
        circ(14,16,1,OUT,False); circ(18,16,1,OUT,False)
        if "Jungle" in n:
            P([(16,6),(10,2),(12,9)],(110,210,120)); P([(17,6),(23,2),(21,9)],(84,190,100))
    elif n=="Robot Hat":
        R([8,8,24,25],(170,178,190)); R([11,13,21,19],(70,80,100),False)
        circ(14,16,2,(120,240,220),False); circ(18,16,2,(120,240,220),False)
        L([(16,8),(16,4)],FERRO,2); circ(16,3,2,(240,90,90))
        R([5,14,8,20],FERRO); R([24,14,27,20],FERRO); L([(13,22),(19,22)],dark,2)
    elif n=="Mime Mask":
        E([8,4,24,27],(246,246,248))
        circ(13,13,2,OUT,False); circ(19,13,2,OUT,False)
        d.arc([12,16,20,23],start=20,end=160,fill=(220,70,80,255),width=2)
        L([(10,8),(13,6)],OUT,2); L([(22,8),(19,6)],OUT,2)
    elif n=="Fish Bowl":
        circ(16,15,11,(190,228,244)); circ(16,15,9,(215,242,252),False)
        E([11,15,21,21],(250,160,70)); P([(20,18),(25,14),(25,22)],(240,130,50))
        circ(13,17,1,OUT,False); circ(22,10,2,(255,255,255),False)
        R([11,25,21,28],(150,190,215))
    elif n=="Diving Helmet":
        circ(16,15,11,(196,150,80)); circ(16,15,7,(120,190,225))
        circ(16,15,7,(90,150,190),False); L([(12,19),(19,10)],(255,255,255),2)
        for a in range(0,360,45):
            circ(int(16+10*math.cos(math.radians(a))),int(15+10*math.sin(math.radians(a))),1,dark,False)
        R([10,25,22,28],escurece((196,150,80)))
    elif n=="Mining Helmet":
        elmo((240,200,90)); circ(16,12,4,(252,240,180)); brilho(16,12,(252,230,150))
    elif n=="Gold Crown":
        P([(6,24),(6,10),(12,17),(16,6),(20,17),(26,10),(26,24)],OURO)
        R([6,21,26,25],escurece(OURO),False)
        circ(11,19,2,(224,48,72),False); circ(16,18,2,(58,98,232),False); circ(21,19,2,(46,202,120),False)
    elif n=="Familiar Wig":
        P([(7,26),(7,13),(12,6),(20,6),(25,13),(25,26),(20,26),(20,15),(12,15),(12,26)],(150,120,190))
        L([(11,9),(11,24)],(190,165,225),2); L([(21,9),(21,24)],(190,165,225),2)
    elif any(k in n for k in ["Helmet","Hat","Hood","Mask"]):
        elmo(c)
        if "Meteor" in n: chama(16,4,3)
        if "Molten" in n: chama(16,4,4)
        if "Shadow" in n:
            P([(8,10),(4,4),(11,6)],dark); P([(24,10),(28,4),(21,6)],dark)
        if "Necro" in n:
            circ(13,17,2,(240,120,60),False); circ(19,17,2,(240,120,60),False)
    # ---- equipamentos: tronco/pernas ----
    elif any(k in n for k in ["Chainmail","Scalemail"]):
        peitoral(c)
        for yy in (13,17,21):
            for xx in (12,16,20): d.arc([xx-3,yy-2,xx+3,yy+3],start=0,end=180,fill=dark+(255,),width=1)
    elif any(k in n for k in ["Breastplate","Suit"]):
        peitoral(c)
        if "Meteor" in n: circ(16,14,2,(250,180,90),False)
        if "Molten" in n: chama(16,15,4)
        if "Necro" in n: L([(12,12),(20,20)],OSSO,2); L([(20,12),(12,20)],OSSO,2)
    elif any(k in n for k in ["Shirt","Jacket","Robe"]):
        peitoral(c,armadura=False)
        if n=="Robe":
            P([(10,20),(22,20),(24,29),(8,29)],c); estrela(16,24,3,(250,230,140))
        if "Tuxedo" in n:
            P([(13,6),(19,6),(16,16)],(250,250,250)); P([(13,7),(16,9),(13,11)],(220,60,70))
            P([(19,7),(16,9),(19,11)],(220,60,70))
        if "Plumber" in n: R([12,14,20,20],(70,110,220),False)
        if "Ninja" in n: L([(10,10),(22,22)],(200,70,70),3)
        if "Jungle" in n:
            P([(11,18),(7,14),(13,13)],(110,210,120)); P([(21,20),(25,16),(19,15)],(84,190,100))
    elif any(k in n for k in ["Greaves","Leggings"]):
        calca(c,greva=True)
        if "Molten" in n: chama(12,24,3); chama(20,24,3)
    elif "Pants" in n:
        calca(c)
        if "Plumber" in n: circ(12,9,2,OURO,False); circ(20,9,2,OURO,False)
    # ---- ferramentas ----
    elif "Hamaxe" in n:
        cabo(9,28,19,13,4)
        P([(4,13),(8,6),(17,3),(24,5),(23,10),(16,7),(10,10),(6,16)],c)  # lado picareta
        P([(20,5),(28,8),(27,17),(20,14)],clareia(c))                    # lado machado
    elif "Pickaxe" in n: picareta(c)
    elif "Axe" in n and "War Axe" not in n: machado(c)
    elif "Hammer" in n or n=="The Breaker":
        martelo(c,grande=n in ("The Breaker","Wooden Hammer"))
        if n=="The Breaker":
            P([(15,5),(12,2),(18,4)],dark); circ(21,9,2,(220,120,240),False)
    elif n=="Grappling Hook":
        for i in range(4): circ(7+i*4,26-i*4,3,FERRO,False)
        L([(19,13),(24,8)],FERRO,4)
        for a in (-50,0,50):
            x=24+6*math.sin(math.radians(a)); y=8-6*math.cos(math.radians(a))
            L([(24,8),(x,y)],FERRO,3); circ(int(x),int(y),2,FERRO)
    elif n=="Ivy Whip":
        L([(7,27),(13,19),(19,15),(24,9)],(74,168,84),4)
        P([(13,19),(7,16),(9,22)],(110,210,120)); P([(19,15),(25,15),(21,20)],(84,190,100))
        for a in (-50,0,50):
            x=24+6*math.sin(math.radians(a)); y=9-6*math.cos(math.radians(a))
            L([(24,9),(x,y)],(96,190,100),3)
    elif n=="Dirt Rod":
        cabo(9,28,20,13,4,MADEIRA_ESC); bloco_mini=(146,98,60)
        R([16,2,29,15],bloco_mini); R([16,2,29,5],(92,186,92),False)
    elif n=="Staff of Regrowth":
        cabo(9,28,20,13,4,(110,80,50))
        P([(21,12),(15,5),(22,3),(25,9)],(96,204,96))
        P([(22,11),(27,5),(28,12)],(74,178,84)); flor_mini=circ(22,8,3,(246,170,200))
    elif n=="Breathing Reed":
        L([(8,27),(23,7)],OUT,8); L([(8,27),(23,7)],(110,200,110),6)
        L([(11,22),(15,24)],(74,160,80),2); L([(16,15),(20,17)],(74,160,80),2)
        E([20,4,27,10],(190,240,190))
    elif "Bucket" in n:
        P([(8,10),(24,10),(22,27),(10,27)],(160,166,178))
        E([8,7,24,13],(90,96,110))
        if "Water" in n: E([9,8,23,12],(80,170,245),False)
        if "Lava" in n:
            E([9,8,23,12],(248,120,44),False); chama(16,7,4)
        d.arc([8,2,24,14],start=180,end=360,fill=FERRO+(255,),width=2)
        L([(11,14),(12,24)],(220,226,236),2)
    # ---- armas ----
    elif n=="War Axe of the Night":
        machado(c,grande=True); brilho(25,6,(200,170,255))
    elif "Phaseblade" in n or "Phasesaber" in n:
        L([(13,19),(26,5)],c,7); L([(13,19),(26,5)],(255,255,255),3)
        cabo(12,20,7,26,5,(60,60,74)); circ(6,27,2,FERRO); brilho(27,10,pale)
    elif "Bow" in n:
        arco(c,chamas=n=="Molten Fury",chifres=n=="Demon Bow")
    elif "Arrow" in n:
        if "Flaming" in n or "Hellfire" in n: flecha((240,150,70),(220,90,60),fogo=True)
        elif "Unholy" in n: flecha((170,110,230),(120,80,190))
        elif "Jester" in n:
            flecha(OURO,(240,150,190)); estrela(10,10,4,(250,220,110))
        else: flecha()
    elif n=="Shuriken":
        for a in (0,90,180,270):
            x=16+11*math.cos(math.radians(a)); y=16+11*math.sin(math.radians(a))
            P([(16,16),(x,y),(16+6*math.cos(math.radians(a+40)),16+6*math.sin(math.radians(a+40)))],(196,200,210))
        circ(16,16,3,(90,96,110))
    elif "Knife" in n:
        P([(26,5),(24,13),(14,20),(11,17),(20,8)],(210,216,226))
        if "Poisoned" in n: P([(26,5),(24,11),(20,12)],(110,220,110))
        cabo(12,19,7,25,4,COURO)
    elif n=="Spiky Ball":
        circ(16,16,8,(120,124,138))
        for a in range(0,360,45):
            x=16+11*math.cos(math.radians(a)); y=16+11*math.sin(math.radians(a))
            L([(16+6*math.cos(math.radians(a)),16+6*math.sin(math.radians(a))),(x,y)],(170,176,188),3)
    elif "Glowstick" in n:
        L([(10,26),(22,8)],OUT,9); L([(10,26),(22,8)],(140,240,150),7)
        L([(12,24),(22,10)],(225,255,230),2)
        if "Sticky" in n:
            for (x,y) in [(9,27),(14,28)]: circ(x,y,3,(110,220,120))
        brilho(25,7,(190,250,200))
    elif n=="Seed":
        P([(16,5),(23,15),(21,25),(11,25),(9,15)],(150,110,70))
        L([(16,8),(16,23)],(190,150,100),2)
        P([(16,8),(11,4),(15,3)],(110,210,120))
    elif n in ("Musket Ball","Meteor Shot","Silver Bullet"):
        if "Bullet" in n:
            P([(13,5),(19,5),(20,15),(12,15)],(220,226,236))
            R([12,15,20,27],(196,150,80)); R([12,15,20,18],(160,110,54),False)
        else:
            circ(16,17,9,c); circ(12,13,3,pale,False)
            if "Meteor" in n: chama(16,8,4)
    elif "Boomerang" in n or "Flamarang" in n:
        cor=(246,132,52) if "Flam" in n else c
        d.arc([4,3,28,27],start=110,end=350,fill=OUT+(255,),width=9)
        d.arc([4,3,28,27],start=110,end=350,fill=cor+(255,),width=7)
        d.arc([7,6,25,24],start=130,end=330,fill=clareia(cor)+(255,),width=2)
        if "Flam" in n: chama(24,6,4); chama(7,23,3)
        if "Enchanted" in n: brilho(24,16,(170,225,255)); estrela(16,20,3,(220,245,255))
    elif "Chakram" in n:
        circ(16,16,10,(96,190,96)); circ(16,16,6,(0,0,0),False)
        for yy in range(32):
            for xx in range(32):
                if (xx-16)**2+(yy-16)**2<36: img.putpixel((xx,yy),(0,0,0,0))
        for a in range(0,360,45):
            x=16+13*math.cos(math.radians(a)); y=16+13*math.sin(math.radians(a))
            P([(16+9*math.cos(math.radians(a-12)),16+9*math.sin(math.radians(a-12))),
               (x,y),(16+9*math.cos(math.radians(a+12)),16+9*math.sin(math.radians(a+12)))],(74,160,80))
    elif n in ("Ball O' Hurt","Blue Moon","Sunfury"):
        for i in range(4): circ(7+i*4,26-i*3,2,FERRO,False)
        circ(21,12,8,c)
        for a in range(0,360,60):
            x=21+11*math.cos(math.radians(a)); y=12+11*math.sin(math.radians(a))
            L([(21+6*math.cos(math.radians(a)),12+6*math.sin(math.radians(a))),(x,y)],dark,3)
        if n=="Sunfury": chama(21,5,4)
        circ(18,9,2,pale,False)
    elif n=="Trident":
        cabo(8,28,16,16,4,(120,150,170))
        L([(10,14),(23,11)],(190,215,230),3)
        for (x1,y1,x2,y2) in [(11,14,8,4),(16,13,16,2),(21,12,24,3)]:
            L([(x1,y1),(x2,y2)],(200,225,240),3)
            P([(x2,y2-2),(x2-2,y2+3),(x2+2,y2+3)],(230,246,252))
    elif n=="Spear" or n=="Dark Lance":
        cabo(7,28,19,12,4,MADEIRA if n=="Spear" else (70,56,110))
        P([(28,3),(24,12),(17,14)],c if n!="Spear" else (210,216,226))
        L([(25,6),(19,12)],pale,1)
        if "Dark" in n: brilho(24,14,(200,170,255))
    elif n=="Demon Scythe":
        cabo(10,28,18,12,4,(90,70,110))
        P([(18,12),(14,4),(24,2),(29,8),(22,10),(19,14)],(190,150,240))
        L([(17,7),(24,5)],(235,220,255),2)
    elif n=="Harpoon":
        arma_fogo((170,176,186))
        L([(26,12),(30,12)],FERRO,3); P([(30,12),(27,9),(27,15)],(220,226,236))
        L([(10,18),(6,24)],(150,110,70),2)
    elif n=="Blowpipe":
        L([(6,26),(25,8)],OUT,8); L([(6,26),(25,8)],(170,140,90),6)
        L([(9,23),(24,10)],(215,190,140),2); E([22,5,28,11],(120,95,60))
    elif n=="Minishark":
        P([(6,16),(14,10),(24,10),(29,14),(27,19),(16,21),(7,20)],(140,168,190))
        P([(13,11),(17,4),(20,11)],(110,140,165))          # barbatana dorsal
        P([(7,15),(2,9),(3,16),(2,22),(7,19)],(110,140,165))  # cauda
        P([(10,20),(24,19),(16,22)],(240,245,250))         # barriga
        circ(24,13,2,OUT,False)
        for x in (23,25,27): P([(x,17),(x+1,20),(x+2,17)],(255,255,255))  # dentes
        P([(11,20),(16,20),(14,28),(10,28)],MADEIRA_ESC)   # empunhadura
    elif n=="Egg Cannon":
        arma_fogo((150,156,168),canhao=True); E([20,3,27,12],(250,244,226))
        circ(23,7,2,(250,210,150),False)
    elif n=="Star Cannon":
        arma_fogo((120,110,170),canhao=True); estrela(23,7,5,(252,222,108))
    elif n=="Zapinator":
        R([7,12,23,17],(90,200,140)); P([(10,17),(16,17),(14,26),(8,26)],(70,160,110))
        circ(25,14,4,(160,250,190)); circ(25,14,2,(240,255,245),False)
        L([(12,12),(10,6)],FERRO,2); circ(10,5,2,(240,90,90))
        brilho(28,7,(170,250,200))
    elif n=="Space Gun":
        R([7,11,25,16],(150,220,235)); P([(25,11),(29,13),(25,16)],(110,190,220))
        P([(10,16),(16,16),(14,26),(8,26)],(90,140,190))
        circ(18,13,2,(250,240,150),False); L([(9,13),(23,13)],(235,252,255),1)
    elif n=="Phoenix Blaster":
        arma_fogo((248,140,56)); chama(25,9,4)
        P([(9,11),(5,6),(11,8)],(240,90,60))
    elif n=="Sandgun":
        arma_fogo((216,190,130)); circ(15,9,5,(228,206,148))
        circ(13,8,1,MADEIRA_ESC,False); circ(17,10,1,MADEIRA_ESC,False)
    elif n=="Musket": arma_fogo((150,154,164),longa=True)
    elif any(k in n for k in ["Pistol","Handgun"]): arma_fogo(c)
    elif n=="Flower of Fire":
        cabo(10,28,18,16,4,(110,170,90))
        for i in range(6):
            a=i*math.pi/3; circ(int(20+6*math.cos(a)),int(11+6*math.sin(a)),4,(248,120,50))
        circ(20,11,4,(252,222,110)); chama(20,8,4)
    elif n=="Magic Missile":
        P([(28,3),(25,14),(14,21),(10,16),(19,7)],(190,110,240))
        P([(12,19),(5,24),(11,26)],(150,84,210)); P([(15,15),(10,8),(17,10)],(150,84,210))
        circ(21,11,2,(240,220,255),False); brilho(8,8,(220,190,255))
    elif n=="Water Bolt":
        P([(8,24),(8,8),(16,11),(24,8),(24,24),(16,21)],(90,150,230))
        P([(16,11),(16,21),(24,24),(24,8)],(130,190,250))
        P([(17,9),(14,15),(17,15),(15,20),(20,13),(17,13)],(250,240,160))
    elif n=="Flamelash":
        cabo(9,28,16,17,4,COURO)
        L([(16,17),(22,12),(20,7),(25,5)],(248,140,56),5)
        chama(25,6,5); chama(19,11,3)
    elif n=="Vilethorn":
        L([(10,28),(16,18),(15,10),(20,5)],(96,160,96),5)
        for (x,y) in [(13,21),(16,14),(18,8)]:
            P([(x,y),(x-6,y-2),(x,y+3)],(150,84,190))
        circ(21,5,3,(190,120,230))
    elif n=="Aqua Scepter": cajado((70,170,235),(120,140,180))
    elif "Staff" in n: cajado(c,MADEIRA_ESC)
    elif n=="Starfury":
        espada((250,216,96)); estrela(12,18,5,(252,240,170)); brilho(24,14,(250,235,170))
    elif n=="Blade of Grass":
        P([(27,4),(24,12),(15,20),(11,16),(19,7)],(96,204,96))
        L([(24,7),(14,17)],(190,245,190),1)
        P([(18,12),(13,9),(15,15)],(74,178,84))
        L([(9,15),(16,22)],(110,170,90),3); cabo(11,20,6,26,4,(90,140,70))
    elif n=="Muramasa": espada((96,150,235),curva=True)
    elif n=="Light's Bane": espada((150,96,210),serrilha=True)
    elif n=="Night's Edge":
        espada((116,86,176)); L([(23,8),(15,16)],(220,90,110),1); brilho(25,12,(200,170,255))
    elif n=="Volcano":
        espada((244,120,44)); chama(24,8,4); chama(18,13,3)
    elif "Shortsword" in n: espada(c,curta=True)
    elif "Sword" in n or "Broadsword" in n: espada(c)
    # ---- materiais ----
    elif "Ore" in n or n in ("Meteorite","Hellstone","Obsidian"):
        base=(70,60,66) if n=="Hellstone" else (52,44,78) if n=="Obsidian" else (128,126,134)
        P([(6,24),(5,15),(11,8),(20,6),(26,12),(27,24)],base)
        P([(11,8),(20,6),(18,14),(10,15)],clareia(base))
        cor=c if "Ore" in n else (248,140,60) if n=="Hellstone" else (170,150,230) if n=="Obsidian" else (220,130,80)
        for (x,y) in [(10,16),(18,12),(15,20),(22,19)]:
            P([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],cor)
            pt(x-1,y-1,(255,255,255))
        if n=="Hellstone": L([(8,22),(15,17),(22,22)],(250,170,70),1)
    elif "Bar" in n:
        P([(10,19),(15,10),(26,10),(28,19)],light)
        P([(7,19),(10,19),(10,26),(7,26)],dark)
        R([10,19,28,26],c); R([10,23,28,26],dark,False)
        L([(16,13),(25,13)],pale,2); L([(13,21),(25,21)],pale,1)
    elif n in ("Sapphire","Ruby","Emerald","Topaz","Amethyst","Diamond"):
        P([(10,6),(22,6),(27,13),(16,28),(5,13)],c)
        P([(10,6),(22,6),(24,13),(8,13)],light)
        P([(8,13),(24,13),(16,28)],mistura(c,(255,255,255),0.25))
        L([(13,6),(12,13),(16,28)],dark,1); L([(19,6),(20,13),(16,28)],dark,1)
        brilho(23,8)
    elif n=="Gel":
        P([(8,26),(7,17),(12,9),(20,9),(25,17),(24,26)],(92,174,246))
        circ(13,18,2,OUT,False); circ(19,18,2,OUT,False)
        d.arc([13,19,19,24],start=20,end=160,fill=OUT+(255,),width=1)
        circ(12,12,2,(220,245,255),False)
    elif n=="Acorn":
        P([(11,13),(21,13),(20,24),(16,28),(12,24)],(196,140,80))
        P([(9,14),(10,8),(16,6),(22,8),(23,14)],(140,95,55))
        L([(16,6),(18,3)],MADEIRA_ESC,2)
    elif n=="Bottle":
        R([13,3,19,7],(196,156,104)); P([(12,7),(20,7),(25,16),(24,28),(8,28),(7,16)],(205,230,242))
        L([(11,13),(10,24)],(255,255,255),2)
    elif n=="Bottled Water":
        R([13,3,19,7],(196,156,104)); P([(12,7),(20,7),(25,16),(24,28),(8,28),(7,16)],(205,230,242))
        P([(10,15),(22,15),(23,27),(9,27)],(80,170,245))
        L([(11,12),(10,24)],(255,255,255),2)
    elif n=="Lens" or n=="Black Lens":
        E([5,9,27,24],(246,240,238))
        circ(16,16,6,(120,90,180) if n=="Lens" else (40,40,54))
        circ(16,16,3,OUT,False); circ(14,13,2,(255,255,255),False)
    elif "Seeds" in n:
        cor={"Corrupt":(150,84,190),"Grass":(110,200,110),"Mushroom":(120,200,220),
             "Jungle":(74,178,84),"Daybloom":(250,214,84),"Moonglow":(110,170,250),
             "Blinkroot":(246,140,190),"Deathweed":(150,90,200),
             "Waterleaf":(90,180,220),"Fireblossom":(250,140,60)}
        cc=next((v for k,v in cor.items() if k in n),(180,150,100))
        P([(7,28),(10,15),(22,15),(25,28)],(196,170,130))  # saquinho
        R([10,12,22,16],MADEIRA_ESC)
        for (x,y) in [(13,21),(17,19),(19,24),(14,25)]: circ(x,y,2,cc,False)
        P([(16,12),(11,6),(16,5)],(110,210,120)); P([(16,12),(21,6),(17,5)],(84,190,100))
    elif n=="Sunflower": flor((250,204,60),(150,100,50),8)
    elif n in ("Daybloom","Moonglow","Blinkroot","Deathweed","Waterleaf","Fireblossom"):
        centro=(90,70,140) if n=="Moonglow" else (250,230,140)
        flor(c,centro,6 if n!="Waterleaf" else 5)
        if n=="Fireblossom": chama(16,9,4)
        if n=="Moonglow": brilho(24,6,(170,215,255))
    elif "Mushroom" in n:
        cogumelo(c)
        if "Glowing" in n: brilho(6,8,(170,240,250)); brilho(26,10,(170,240,250))
        if "Vile" in n: circ(16,11,2,(220,180,250),False)
    elif n=="Purification Powder" or n=="Vile Powder":
        cor=(170,230,250) if "Purification" in n else (170,110,220)
        P([(7,28),(10,14),(22,14),(25,28)],(150,120,170) if "Vile" in n else (190,170,140))
        R([10,11,22,15],MADEIRA_ESC); E([10,7,22,13],cor)
        brilho(8,8,cor); brilho(25,10,cor)
    elif n=="Rotten Chunk":
        E([6,12,26,27],(170,110,120)); circ(12,17,4,(200,140,150),False)
        circ(20,20,3,(140,84,96),False); circ(15,14,2,(120,170,110),False)
    elif n=="Worm Tooth":
        P([(11,5),(21,5),(20,17),(16,28),(12,17)],OSSO)
        L([(14,8),(15,20)],(210,200,180),2); R([11,5,21,9],(220,210,190),False)
    elif n=="Chain":
        for i in range(4):
            d.ellipse([5+i*6,21-i*5,14+i*6,29-i*5],outline=OUT+(255,),width=3)
            d.ellipse([5+i*6,21-i*5,14+i*6,29-i*5],outline=FERRO+(255,),width=2)
    elif n=="Shadow Scale":
        P([(16,4),(25,12),(23,24),(16,28),(9,24),(7,12)],(96,72,150))
        d.arc([10,9,22,21],start=0,end=180,fill=(170,140,230,255),width=2)
        d.arc([12,15,20,24],start=0,end=180,fill=(140,110,205,255),width=2)
    elif n=="Hook":
        L([(10,27),(18,12)],FERRO,4)
        d.arc([13,3,27,17],start=270,end=140,fill=FERRO+(255,),width=4)
        P([(14,6),(10,10),(16,11)],(220,226,236))
    elif n=="Cobweb":
        for a in range(0,360,45):
            L([(16,16),(16+12*math.cos(math.radians(a)),16+12*math.sin(math.radians(a)))],(235,238,245),1)
        for r in (5,9,12):
            pts=[(16+r*math.cos(math.radians(a)),16+r*math.sin(math.radians(a))) for a in range(0,361,45)]
            L(pts,(210,215,228),1)
        circ(16,16,2,(90,90,110))
    elif n=="Bone":
        L([(10,22),(22,10)],OSSO,7)
        for (x,y) in [(8,20),(11,25),(21,7),(24,12)]: circ(x,y,4,OSSO)
        L([(12,20),(20,12)],(255,255,250),2)
    elif n=="Stinger":
        P([(10,6),(22,6),(18,20),(16,28),(14,20)],(240,200,80))
        L([(11,12),(21,12)],(90,80,60),3); L([(13,18),(19,18)],(90,80,60),3)
    elif n=="Vine":
        L([(16,28),(10,20),(21,14),(15,6)],(74,168,84),4)
        P([(12,21),(5,18),(8,25)],(110,210,120)); P([(19,14),(26,11),(24,18)],(84,190,100))
        P([(15,7),(10,3),(16,2)],(96,204,96))
    elif n=="Silk":
        P([(8,10),(24,7),(25,24),(9,27)],(246,242,248))
        L([(10,13),(23,11)],(215,205,230),2); L([(10,18),(24,16)],(225,218,240),2)
        L([(10,23),(24,21)],(215,205,230),2)
    elif "Thread" in n:
        R([11,8,21,25],MADEIRA); R([10,6,22,9],MADEIRA_ESC); R([10,24,22,27],MADEIRA_ESC)
        for y in (12,15,18,21): L([(11,y),(21,y)],c,3)
        L([(21,21),(27,26)],c,1)
    elif n=="Leather":
        P([(10,5),(22,7),(26,14),(21,17),(23,26),(15,24),(9,27),(8,18),(5,13)],(170,120,80))
        L([(12,10),(20,20)],(140,95,60),1); circ(16,15,2,(196,150,105),False)
    elif n=="Goldfish":
        E([5,11,24,22],(250,170,70)); P([(23,16),(29,10),(29,23)],(240,140,50))
        circ(10,15,2,OUT,False); d.arc([14,12,20,21],start=270,end=90,fill=(220,120,44,255),width=2)
        circ(7,8,2,(190,230,250),False); circ(11,5,1,(190,230,250),False)
    elif n=="Coral":
        L([(16,28),(16,16)],(246,130,150),5)
        L([(16,20),(9,13)],(246,130,150),4); L([(16,17),(23,10)],(250,150,170),4)
        L([(9,13),(7,8)],(250,150,170),3); L([(23,10),(25,5)],(246,130,150),3)
        for (x,y) in [(16,14),(7,7),(25,4),(16,28)]: circ(x,y,2,(255,190,205))
    elif n=="Shark Fin":
        P([(8,24),(14,8),(20,6),(24,24)],(130,160,185))
        L([(14,10),(15,22)],(190,215,232),2)
        L([(4,25),(10,22),(16,25),(22,22),(28,25)],(90,180,235),3)
    elif n=="Feather":
        P([(22,4),(26,12),(18,24),(8,27),(10,16),(16,7)],(246,246,250))
        L([(10,26),(22,7)],(200,205,220),2)
        for i in range(4): L([(13+i*2,21-i*3),(19+i*1,19-i*3)],(215,220,232),1)
    elif n=="Antlion Mandible":
        P([(12,27),(8,14),(12,5),(16,12),(15,24)],(210,180,130))
        P([(20,27),(24,14),(20,5),(16,12),(17,24)],(196,164,112))
        circ(16,25,4,(170,140,96))
    elif n=="Illegal Gun Parts":
        R([5,12,22,16],(120,124,138)); P([(8,16),(14,16),(12,24),(7,24)],MADEIRA_ESC)
        circ(24,22,5,FERRO); circ(24,22,2,OUT,False)
        for a in range(0,360,60):
            pt(int(24+5*math.cos(math.radians(a))),int(22+5*math.sin(math.radians(a))),FERRO)
        L([(6,8),(20,8)],FERRO,2)
    elif n=="Jungle Spores":
        for (x,y,r) in [(12,19,7),(21,15,6),(16,9,5)]:
            circ(x,y,r,(110,220,130)); circ(x-2,y-2,2,(220,255,225),False)
        brilho(7,7,(180,250,190))
    elif n=="Tattered Cloth":
        P([(8,6),(24,8),(22,16),(26,20),(18,24),(20,28),(12,24),(7,27),(9,17),(5,12)],(190,170,150))
        L([(11,10),(20,12)],(160,140,120),1); circ(15,17,2,(140,120,105),False)
    # ---- fallback por categoria (nunca caixinha generica) ----
    elif cat=="Armas": espada(c)
    elif cat=="Ferramentas": picareta(c)
    elif cat=="Blocos": bloco(c)
    elif cat=="Pocoes": frasco(c)
    elif cat=="Equipamentos": elmo(c)
    elif cat=="Material":
        P([(16,5),(25,14),(16,27),(7,14)],c); P([(16,5),(20,14),(16,21),(12,14)],light)
    else: bau(c)
    return img

def main():
    linhas=montar()
    os.makedirs(os.path.join(RAIZ,"data"),exist_ok=True)
    os.makedirs(os.path.join(RAIZ,"romfs","sprites"),exist_ok=True)
    campos=["indice","id_interno","nome_en","nome_interno","nome_pt_br",
      "categoria","max_stack","disponibilidade_3ds","injetavel","vitrine",
      "fonte","confianca","observacao","arquivo_sprite"]
    def linha_csv(l):
        return [l["indice"],l["id"],l["nome_en"],l["nome_interno"],l["nome_pt"],
          l["categoria"],l["max_stack"],l["disp"],l["injetavel"],l["vitrine"],
          l["fonte"],l["confianca"],l["obs"],l["sprite"]]
    with open(os.path.join(RAIZ,"data","itens.csv"),"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(campos)
        for l in linhas: w.writerow(linha_csv(l))
    # header consumivel pelo app (ASCII, sem depender de fonte com acentos)
    def esc(s): return s.replace("\\","\\\\").replace('"','\\"')
    with open(os.path.join(RAIZ,"source","itens_gerados.h"),"w",encoding="utf-8") as f:
        f.write("/* GERADO por tools/gerar_itens.py - nao editar a mao.\n")
        f.write(" * Terraria Editor 3DS - base de itens (subconjunto validado).\n")
        f.write(" * Icones ORIGINAIS em romfs:/sprites/NNNN.png (nao sao sprites oficiais).\n")
        f.write(" * injetavel=0 em tudo: escrita em save ainda nao confirmada.\n")
        f.write(" * vitrine=1: nao existe no 3DS, nunca injetar. */\n#pragma once\n\n")
        f.write("typedef struct {\n    int id; /* ID interno (PC/exclusivo, ver CSV) */\n")
        f.write("    const char *nome; /* pt-BR em ASCII, ou EN se pt nao confirmado */\n")
        f.write("    const char *nome_en;\n    const char *nome_interno;\n")
        f.write("    const char *categoria; /* Ferramentas/Armas/Blocos/Pocoes/Material/Equipamentos/Diversos */\n")
        f.write("    int maxStack;\n    int injetavel;\n    int vitrine;\n")
        f.write("    const char *sprite; /* caminho em romfs:/ */\n} ItemTerrariaGerado;\n\n")
        f.write("static const ItemTerrariaGerado ITENS_GERADOS[] = {\n")
        for l in linhas:
            nome=ascii_fold(l["nome_pt"] or l["nome_en"])
            f.write('    {%d, "%s", "%s", "%s", "%s", %d, %d, %d, "romfs:/%s"},\n'%(
              l["id"],esc(nome),esc(l["nome_en"]),esc(l["nome_interno"]),
              l["categoria"],l["max_stack"],l["injetavel"],l["vitrine"],l["sprite"]))
        f.write("};\n\n#define NUM_ITENS_GERADOS (sizeof(ITENS_GERADOS) / sizeof(ITENS_GERADOS[0]))\n")
        f.write("#define NUM_SPRITES_GERADOS %d\n"%len(linhas))
    # icones + manifesto + zip
    manifesto=io.StringIO(); mw=csv.writer(manifesto)
    mw.writerow(["indice","id_interno","nome_interno","arquivo","largura","altura","sha256"])
    zip_path=os.path.join(RAIZ,"tools","sprites.zip")
    with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
        for l in linhas:
            img=icone(l); buf=io.BytesIO(); img.save(buf,format="PNG",optimize=True)
            dados=buf.getvalue()
            with open(os.path.join(RAIZ,"romfs",l["sprite"]),"wb") as f: f.write(dados)
            z.writestr(l["sprite"],dados)
            mw.writerow([l["indice"],l["id"],l["nome_interno"],l["sprite"],32,32,
                         hashlib.sha256(dados).hexdigest()])
        texto_manifesto=manifesto.getvalue()
        z.writestr("sprites/manifesto.csv",texto_manifesto)
        z.writestr("MANIFESTO.txt",
          "Terraria Editor 3DS - icones originais (NAO sao sprites oficiais)\n"
          "Total de icones PNG 32x32: %d\n"
          "Extrair na raiz do projeto: unzip -o tools/sprites.zip -d romfs\n"
          "(gera romfs/sprites/0001.png ... romfs/sprites/%04d.png)\n"
          "Verificar: python3 tools/verificar_sprites.py\n"%(len(linhas),len(linhas)))
    with open(os.path.join(RAIZ,"romfs","sprites","manifesto.csv"),"w",encoding="utf-8") as f:
        f.write(texto_manifesto)
    print("itens:",len(linhas))
    print("com pt-BR:",sum(1 for l in linhas if l["nome_pt"]))
    print("vitrine:",sum(l["vitrine"] for l in linhas))
    from collections import Counter
    print("categorias:",dict(Counter(l["categoria"] for l in linhas)))
    print("maxStack:",dict(Counter(l["max_stack"] for l in linhas)))
    print("zip bytes:",os.path.getsize(zip_path))

if __name__=="__main__":
    main()
