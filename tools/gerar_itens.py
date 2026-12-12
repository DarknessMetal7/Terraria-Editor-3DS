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

ICONES: pixel-art ORIGINAL gerada por este codigo (forma por categoria +
cor por material/hash). NAO sao sprites oficiais do Terraria e nao devem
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

# ---------- icones originais 32x32 ----------
CORES_MATERIAL = [("Copper",(184,115,51)),("Iron",(150,150,158)),
 ("Silver",(205,210,218)),("Gold",(240,200,60)),("Platinum",(220,228,235)),
 ("Tin",(190,180,160)),("Lead",(105,110,130)),("Tungsten",(140,160,140)),
 ("Wood",(150,105,60)),("Wooden",(150,105,60)),("Stone",(135,135,140)),
 ("Dirt",(140,95,60)),("Demonite",(110,80,160)),("Meteor",(170,90,70)),
 ("Molten",(230,110,40)),("Hellstone",(200,80,50)),("Obsidian",(60,50,90)),
 ("Shadow",(90,70,140)),("Necro",(120,115,100)),("Jungle",(80,170,90)),
 ("Cactus",(70,160,80)),("Glass",(190,225,235)),("Sand",(225,205,150)),
 ("Clay",(175,130,110)),("Ash",(110,105,105)),("Mud",(120,90,65)),
 ("Ebonstone",(95,80,120)),("Gray",(140,140,145)),("Red",(205,70,70)),
 ("Blue",(80,120,220)),("Green",(80,190,100)),("Pink",(240,150,190)),
 ("Yellow",(245,215,80)),("Purple",(160,90,210)),("White",(240,240,240)),
 ("Black",(70,70,80)),("Sapphire",(60,100,230)),("Ruby",(220,50,70)),
 ("Emerald",(50,200,120)),("Topaz",(240,180,70)),("Amethyst",(170,100,220)),
 ("Diamond",(200,240,245)),("Gel",(90,170,240)),("Heart",(235,80,100)),
 ("Life",(235,80,100)),("Mana",(90,140,250)),("Fallen Star",(250,220,110)),
 ("Star",(250,220,110)),("Soul of Blight",(150,230,170)),
 ("Zapinator",(120,240,160)),("Egg",(245,235,210)),("Zenith",(200,160,255)),
 ("Snowfall",(235,245,255)),("Torch",(245,170,70)),("Bone",(235,230,210)),
 ("Feather",(240,240,245)),("Mushroom",(200,90,80)),("Glowing",(110,220,230))]
def cor_de(linha):
    nome=linha["nome_en"]
    for k,c in CORES_MATERIAL:
        if k in nome: return c
    h=int(hashlib.sha256(linha["nome_interno"].encode()).hexdigest()[:6],16)
    return (90+h%140, 90+(h>>8)%140, 90+(h>>16)%140)
def escurece(c,f=0.55): return tuple(int(x*f) for x in c)
def clareia(c,f=1.35): return tuple(min(255,int(x*f)) for x in c)

def icone(linha):
    img=Image.new("RGBA",(32,32),(0,0,0,0)); d=ImageDraw.Draw(img)
    c=cor_de(linha); dark=escurece(c); light=clareia(c); out=(25,20,35,255)
    cat=linha["categoria"]; nome=linha["nome_en"]
    def poly(p,fill): d.polygon(p,fill=fill+(255,),outline=out)
    def rect(p,fill): d.rectangle(p,fill=fill+(255,),outline=out)
    def ell(p,fill): d.ellipse(p,fill=fill+(255,),outline=out)
    if cat=="Blocos":
        rect([6,6,25,25],c); rect([6,6,25,11],light)
        h=int(hashlib.sha256(linha["nome_interno"].encode()).hexdigest()[:4],16)
        for i in range(5):
            x=8+(h>>(i*3))%16; y=13+(h>>(i*2+1))%11
            d.rectangle([x,y,x+2,y+2],fill=dark+(255,))
        if "Wall" in nome: 
            for x in (12,19): d.line([x,6,x,25],fill=dark+(255,),width=2)
    elif cat=="Pocoes":
        rect([13,4,18,9],dark); poly([(13,9),(18,9),(23,18),(23,26),(9,26),(9,18)],c)
        ell([12,19,16,23],light); d.rectangle([10,23,21,25],fill=dark+(255,))
    elif cat=="Ferramentas":
        d.line([9,24,21,12],fill=(140,95,55,255),width=4)  # cabo
        if "Pickaxe" in nome or "Hamaxe" in nome:
            poly([(8,10),(16,4),(26,8),(24,12),(16,9),(10,14)],c)
        elif "Axe" in nome:
            poly([(16,5),(27,9),(25,18),(17,15)],c)
        elif "Hammer" in nome or "Breaker" in nome:
            rect([15,4,27,13],c)
        else:
            ell([17,5,27,15],c); d.line([22,10,12,22],fill=dark+(255,),width=3)
    elif cat=="Armas":
        if "Bow" in nome or "Repeater" in nome:
            d.arc([7,4,25,27],start=300,end=60,fill=c+(255,),width=4)
            d.line([20,6,20,25],fill=light+(255,),width=2)
            d.line([8,16,24,16],fill=dark+(255,),width=2)
        elif "Arrow" in nome or "Bullet" in nome or "Shot" in nome or "Knife" in nome or "Shuriken" in nome:
            d.line([7,25,23,9],fill=dark+(255,),width=3)
            poly([(23,5),(27,5),(27,9)],c); poly([(7,25),(11,27),(7,21)],light)
        elif "Boomerang" in nome or "Chakram" in nome or "Flamarang" in nome:
            d.arc([6,6,26,26],start=20,end=300,fill=c+(255,),width=6)
        elif "Gun" in nome or "Pistol" in nome or "Musket" in nome or "Cannon" in nome or "Minishark" in nome or "Blaster" in nome or "Zapinator" in nome or "Sandgun" in nome or "Blowpipe" in nome:
            rect([5,12,24,17],c); rect([8,17,13,24],dark); rect([24,13,28,16],dark)
        elif "Staff" in nome or "Scepter" in nome or "Bolt" in nome or "Vilethorn" in nome or "Missile" in nome or "Flamelash" in nome or "Scythe" in nome or "Flower" in nome:
            d.line([10,27,20,11],fill=(140,95,55,255),width=4); ell([17,3,27,13],c); ell([20,6,24,10],light)
        else:  # espada/lanca generica
            poly([(22,4),(27,5),(14,20),(11,17)],c)
            d.line([11,17,7,23],fill=dark+(255,),width=4)
            d.line([8,15,15,22],fill=(90,70,40,255),width=3)
    elif cat=="Equipamentos":
        if any(k in nome for k in ["Boots"]):
            poly([(10,6),(17,6),(17,20),(25,20),(25,26),(10,26)],c)
        elif any(k in nome for k in ["Shirt","Chainmail","Scalemail","Suit","Breastplate","Robe"]):
            poly([(12,6),(20,6),(26,12),(22,14),(22,26),(10,26),(10,14),(6,12)],c)
        elif any(k in nome for k in ["Pants","Greaves","Leggings"]):
            poly([(10,6),(22,6),(23,26),(18,26),(16,15),(14,26),(9,26)],c)
        else:  # elmo/chapeu/acessorio
            poly([(8,20),(10,9),(16,5),(22,9),(24,20)],c); rect([7,20,25,24],dark)
    elif cat=="Material":
        if "Bar" in nome:
            poly([(7,20),(12,12),(24,12),(26,20)],c); rect([7,20,26,24],dark)
        elif "Ore" in nome or "Meteorite" in nome or "Hellstone" in nome:
            rect([6,10,25,25],(125,120,125)); 
            for x,y in [(10,14),(18,12),(14,20),(21,19)]:
                d.rectangle([x,y,x+3,y+3],fill=c+(255,))
        elif "Coin" in nome:
            ell([8,8,24,24],c); ell([12,12,20,20],light)
        elif any(k in nome for k in ["Sapphire","Ruby","Emerald","Topaz","Amethyst","Diamond"]):
            poly([(16,5),(25,13),(16,27),(7,13)],c); poly([(16,5),(21,13),(16,20),(11,13)],light)
        elif "Seeds" in nome or "Mushroom" in nome or "Sunflower" in nome or "Daybloom" in nome or "Moonglow" in nome or "Blinkroot" in nome or "Deathweed" in nome or "Waterleaf" in nome or "Fireblossom" in nome:
            d.line([16,27,16,15],fill=(70,160,80,255),width=3); ell([9,5,23,17],c); ell([13,8,19,14],light)
        else:
            poly([(16,6),(25,16),(16,26),(7,16)],c); ell([13,12,19,18],light)
    else:  # Diversos
        if "Coin" in nome:
            ell([8,8,24,24],c); ell([12,12,20,20],light)
        elif "Chest" in nome or "Safe" in nome or "Piggy" in nome:
            rect([6,12,25,25],c); poly([(6,12),(10,7),(22,7),(25,12)],dark); rect([14,15,18,20],light)
        elif "Crystal" in nome or "Star" in nome or "Orb" in nome or "Soul" in nome:
            poly([(16,4),(20,13),(28,13),(21,18),(24,27),(16,21),(8,27),(11,18),(4,13),(12,13)],c)
        elif "Worm" in nome:
            for i,x in enumerate(range(6,24,6)): ell([x,14-i*2,x+8,22-i*2],c)
        else:
            rect([8,9,24,25],c); rect([8,9,24,14],light); rect([14,16,18,21],dark)
    # Item que nao existe no 3DS: icone igual aos demais. Quem marca
    # e a UI, com contorno vermelho no quadro da grade (regra do
    # usuario 2026-12-11: nada de texto/moldura assada no icone).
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
