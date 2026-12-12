# Itens e sprites — base de dados (2026-12-11)

por DarknessMetal7

## Resumo do que foi entregue

| Arquivo | O que é |
|---|---|
| `data/itens.csv` | Base de itens (420 linhas + cabeçalho), UTF-8 |
| `source/itens_gerados.h` | Mesma base em C, pronta para o app (ASCII) |
| `romfs/sprites/0001.png` … `0420.png` | 420 ícones originais 32×32 |
| `romfs/sprites/manifesto.csv` | Manifesto com sha256 de cada PNG |
| `tools/sprites.zip` | Pacote para o CI (sprites/ + manifestos), ~200 KB |
| `tools/gerar_itens.py` | Gerador (dados + ícones + zip), reproduzível |
| `tools/verificar_sprites.py` | Verificação de contagem/integridade |

**420 itens** (antes: 71, sem IDs nem sprites): 418 que existem na versão
3DS + **2 de vitrine** (posteriores ao 3DS, marcados `vitrine=1`, nunca
injetáveis). **214 com nome pt-BR confirmado**; os demais exibem o nome em
inglês e levam a observação "nome pt nao confirmado" — nenhuma tradução
foi inventada.

Categorias: Armas 96, Equipamentos 84, Material 73, Diversos 66,
Ferramentas 38, Blocos 37, Poções 26.
maxStack: 1×201, 999×129, 99×54, 30×25, 20×4, 100×5, 50×1, 75×1.

> **Nada é injetável ainda.** Todas as linhas têm `injetavel=0`: o formato
> do save do Terraria 3DS continua em estudo (ver README), então o ID
> interno listado é referência de pesquisa, **não** uma garantia de que
> escrever esse número no save do 3DS produz esse item. Só virar
> `injetavel=1` depois do estudo de formato com save real descartável.

## Por que subconjunto, e não "todos os itens do 3DS"

A versão 3DS equivale ao PC **1.2.1**, com pedaços de 1.2.2 a 1.3.1, mais
conteúdo exclusivo. Só a faixa PC 1.0–1.2.1.2 já vai até o ID 1866, e a
parte 1.2.2–1.3.1 que entrou no 3DS **não é documentada item a item**
(a wiki lista sistemas/drops, ex.: Duke Fishron e seus drops, pesca,
minecarts, poções de peixe — sem enumerar cada item). Montar ~1.900 linhas
exigiria chutar disponibilidade e maxStack de centenas de itens. Em vez
disso, a base entregue é o subconjunto que dá para defender linha a linha:

- **IDs −48…−1** (48): ferramentas/armas de minério alternativo da 1.2
  (platina, tungstênio, chumbo, estanho, fasesabres, cobre, prata, ouro).
  Fonte: guia da Steam (não oficial) → confiança **média**.
- **IDs 1…363** (363): lançamento oficial até 1.0.6.1, todos anteriores à
  1.2, logo dentro do equivalente 1.2.1 do 3DS. Nomes EN/internos da wiki
  EN; nomes pt-BR dos IDs 1…200 da wiki pt (a página pt **trunca em 200**
  com "O número máximo de ciclos foi atingido" — por isso 201…363 estão
  sem pt-BR confirmado).
- **Extras confirmados um a um** (7): Cajado de Ametista (739) e Cajado de
  Rubi (743), da faixa 1.2; Worm/isca (2002), porque critters e pesca
  1.2.3–1.2.4 estão na lista de conteúdo pós-1.2.1 do 3DS; e os
  exclusivos Alma da corrosão (5017), Canhão de ovos (5058), Recheio
  amaldiçoado (5064) e Zapinador (5075).
- **Vitrine** (2): Zenith (4956, item da 1.4) e Snowfall Block (3755,
  faixa 1.3.2) — existem só para demonstrar/marcar a regra: posterior ao
  3DS = visível igual aos demais, só com contorno vermelho no quadro
  da grade (desenhado pela UI, sem texto/moldura assada no ícone),
  nunca injetável.

### Lacunas conhecidas (não inventar)

- IDs 364…1866 (1.1 → 1.2.1.2) e a seleção 1.2.2–1.3.1 do 3DS: **fora**
  da base até haver fonte item a item com disponibilidade 3DS e maxStack.
  Isso inclui itens da lista antiga de 71 que não puderam ser confirmados
  nesta rodada: Rede de Insetos, Vara de Pescar de Madeira, Corda, Neve,
  Tijolo de Pedra e "Isca" genérica (a isca confirmada é o Worm, 2002).
- Exclusivos 3DS além dos 4 incluídos (armaduras de dragão/titã/espectral,
  Sharanga, Tizona, Tonbogiri, Repetidora vulcânica, mascotes etc.):
  nomes conhecidos, mas IDs não confirmados um a um nesta rodada.
- **Tinturas (dyes) não existem no 3DS** (limitação técnica declarada no
  FAQ de lançamento) — nenhum item de tintura entra, nem de vitrine.
- IDs exclusivos 5xxx **colidem** com IDs da 1.4 do PC (ex.: 5058 no PC é
  outro item). O CSV marca `disponibilidade_3ds=exclusivo_3ds`; nunca
  misturar os dois espaços de ID.
- Nome pt-BR pode diferir do texto dentro do jogo 3DS (a wiki pt traduz a
  partir do PC). Conferir na tela do jogo quando houver teste real.

## maxStack: regra e exceções

Regra geral old-gen/3DS (tabela da wiki, seção "Stack" de Items):
equipamento (armas/ferramentas/armadura/acessório) **1**; moedas de
cobre/prata/ouro **100**, platina **999**; invocação de chefe/evento **20**;
poções/comida **30**; consumíveis e móveis **99**; blocos, munição e
material **999**. A própria wiki avisa que há exceções por item, então
cada linha do CSV carrega `confianca` e `observacao`. Exceções aplicadas
com fonte pontual:

- Bomba e Bomba Grudenta **100**, Dinamite **30** (histórico do item:
  1.2 subiu de 5 para 30), Granada **99** — a lista antiga usava 99 para
  bomba/dinamite, o que estava errado para a era 1.2.
- Poções de mana empilham mais que 30 (tiers 50/75/99): Poção de Mana
  Simples **50**, Poção de Mana **75** — marcados "confirmar no jogo".
- Cristal da Vida **99** (já era assim na lista antiga); Cristal de Mana
  **99** por analogia, a confirmar.
- Balde Vazio **99**; Chave das Sombras **1** (reutilizável).

Categoria e maxStack foram derivados por regra de nome em
`tools/gerar_itens.py` (`classificar` + `CAT_EXC`/`MAX_EXC`), com revisão
manual da lista por categoria. Itens ambíguos (ex.: Peças Ilegais de Arma,
Livro, Caneca) ficaram com confiança média/baixa na observação.

## Ícones: originais, NÃO sprites oficiais

Os sprites do Terraria são obra protegida da Re-Logic. A wiki licencia o
**texto** da comunidade em CC BY-NC-SA 3.0, mas isso não cobre
automaticamente os assets do jogo (a página de copyright da wiki separa
"conteúdo que podemos licenciar" do material da Re-Logic, e as regras da
wiki tratam imagens do jogo com licença própria da Re-Logic). Sem uma
base legal clara para redistribuir os sprites oficiais embutidos no
homebrew, **nenhum sprite oficial foi baixado ou embutido**.

Em vez disso, cada item tem um **ícone pixel-art original 32×32 gerado por
código** (`tools/gerar_itens.py`, função `icone()`), **redesenhado item a
item em 2026-12-11** depois do teste no 3DS real (os ícones antigos eram
genéricos demais — "caixinhas parecidas"). A regra do redesenho, pedida
pelo Guigo: **o mais parecido possível com o item real para reconhecer
pelo desenho**, mantendo o desenho nosso (sem extrair sprite oficial).
Cada ícone combina três coisas, nesta ordem: **silhueta característica**
do item, **cor do material/item** e um **detalhe marcante** quando cabe
em 32×32 sem virar ruído. Contorno escuro consistente e fundo
transparente, para ler bem no fundo roxo escuro da grade (~36 px) e no
painel (96×96, escala nearest). Item que não existe no 3DS (Zenith,
Snowfall Block) tem ícone igual aos demais — quem marca é a UI, com
contorno vermelho no quadro da grade, sem texto (regra do usuário,
2026-12-11). São ícones de identificação fiéis ao item, **não** réplicas
pixel a pixel dos sprites do jogo, e não devem ser descritos como
"sprites do Terraria".

Formas por tipo (despacho por nome do item, não só por categoria):

- **Armas/ferramentas:** espada larga diagonal com guarda e cabo (curta
  mais curta; Muramasa curvada tipo katana; Light's Bane serrilhada roxa;
  Blade of Grass verde-folha; Night's Edge roxa com fio vermelho; Volcano
  com chamas; Starfury dourada com estrela; Zenith com lâmina arco-íris e
  brilho); fasesabres/faselâminas com lâmina brilhante de núcleo branco na
  cor do nome; arco em "C" com corda e flecha encaixada (Demon Bow roxo
  com chifres, Molten Fury com chamas nas pontas); flecha diagonal com
  penas (flamejante com fogo, profana roxa, do Jester com estrela);
  picareta com cabeça curva de duas pontas, machado em cunha com fio
  claro, martelo de cabeça retangular, hamaxe combinando os dois lados;
  pistola de perfil, mosquete longo com coronha de madeira, Minishark em
  forma de tubarão (barbatana, cauda, dentes), Space Gun futurista ciano,
  Phoenix Blaster laranja com chama, Sandgun com areia, Egg Cannon e Star
  Cannon como canhão (ovo/estrela na boca), Zapinator verde com antena;
  cajado/cetro com orbe na cor da gema, Flower of Fire como flor em
  chamas, Magic Missile roxo, Water Bolt como livro com raio, Flamelash
  como chicote de fogo, Vilethorn como vinha com espinhos, Demon Scythe
  como foice; bumerangue em crescente, Thorn Chakram como anel com
  espinhos, mangual (Ball O' Hurt/Blue Moon/Sunfury) com corrente e bola
  de espinhos; lança/tridente/lança sombria, arpão, zarabatana, shuriken
  de 4 pontas, faca de arremesso (envenenada com ponta verde), glowstick
  brilhante, munição (bola de mosquete, bala de prata em cartucho, tiro
  de meteoro com chama).
- **Equipamentos:** elmo com visor e proteção do nariz (Shadow com
  chifres, Necro com olhos laranja, Meteor/Molten com chama, Mining com
  lâmpada, Diving redondo com vigia); chapéus próprios (Wizard pontudo
  com estrela, Top Hat com faixa, Summer de palha, Bunny Hood com
  orelhas, boné do Plumber/Hero, Archaeologist, Ninja Hood com faixa dos
  olhos, Robot quadrado com antena, Mime Mask branca, Fish Bowl com
  peixinho dentro, Gold Crown com gemas, Familiar Wig como cabelo);
  peitoral/camiseta com mangas (chainmail com anéis, scalemail com
  escamas, tuxedo com gravata borboleta, robe longa com estrela); calça e
  grevas de duas pernas (grevas com joelheira); botas de perfil (Hermes
  com asa, Rocket com chama, Flipper como nadadeiras); acessórios pelo
  objeto real: relógio de bolso, medidor de profundidade, óculos de
  proteção/escuros, anel com gema (Band), espelho mágico oval com cabo,
  nuvem na garrafa, escudo de cobalto, ferradura, balão vermelho, orbe
  das sombras, caveira de obsidiana com olhos de fogo, garras, tornozeleira
  com asinha, almofada de pum rosa, algema, aglet, boneco vodu com alfinete.
- **Poções/comida:** frasco de vidro com rolha e **líquido na cor de cada
  poção** (cura vermelha, mana azul, restauração rosa, obsidian skin
  roxo-escura, swiftness verde-água, spelunker dourada, night owl azul
  escura, gravitation roxa etc. — tabela `COR_POCAO` no gerador), frasco
  menor nas "Lesser", e um símbolo do efeito sobre o líquido (cruz na
  cura, estrela na mana, coração na restauração, olho na hunter, alvo na
  archery, ondas na water walking…); Ale em caneca com espuma, Bowl of
  Soup em tigela com vapor.
- **Blocos/construção:** bloco quadrado com textura do material (terra
  marrom com pontinhos, pedra rachada, areia, cinzas, lama, argila,
  ebonstone roxo, snowfall branco com flocos), tijolo com fiadas e juntas
  desencontradas na cor do material, parede como painel mais escuro do
  mesmo material, plataforma de madeira com suportes, vidro com brilho
  diagonal, madeira com veio e nó, tocha com chama (Tiki Torch de bambu),
  Spike como fileira de espinhos, Cactus verde com braços e flor.
- **Materiais:** minério como pedra cinza com veios na cor do metal
  (meteorito/hellstone/obsidiana como rocha própria, hellstone com
  rachaduras de lava), barra como lingote com topo claro e frente na cor
  do metal, moeda redonda com estrela, gema facetada na cor dela, gel
  azul com carinha, coração, lente como olho (Black Lens escura),
  cogumelo com chapéu e pintas (Vile roxo, Glowing ciano brilhante),
  sementes em saquinho com broto e pontinhos na cor da planta, flores
  próprias (girassol, daybloom amarela, moonglow azul, blinkroot rosa,
  deathweed roxa, waterleaf azul, fireblossom com chama), bolota,
  garrafa vazia/água engarrafada, osso, corrente de elos, gancho, teia,
  ferrão listrado, vinha com folhas, seda dobrada, carretel de linha,
  couro, peixinho dourado, coral rosa, barbatana de tubarão na água,
  pena, mandíbula, peças de arma, chave dourada/das sombras, esporos da
  selva, pano rasgado, alma da corrosão como chama espectral verde.
- **Móveis/diversos:** porta, mesa, cadeira, banco, baú com tampa e fecho
  (dourado/das sombras na cor), fornalha de pedra com fogo (Hellforge
  escura), bigorna de perfil, bancada, serraria com disco, estátua de
  anjo com asas / de armadura, porquinho com moeda entrando, vela, lustre
  e candelabro com velas, lanternas (corrente, chinesa vermelha, caveira,
  poste), livro e estante de livros, bomba com pavio (grudenta com gosma
  verde), dinamite em feixe, granada segmentada, placa, vaso de argila /
  rosa com flor, cama com travesseiro e cobertor, lápide, tear, piano com
  teclas, cômoda com espelho, banheira com espuma, bandeira no mastro na
  cor dela, barril/keg com aros, panela com vapor, cofre com dial, lata
  de lixo, trono, vaso sanitário, relógio de pêndulo, olho suspeito
  (olho do Eye of Cthulhu com veias), comida de verme, recheio
  amaldiçoado como assado com osso, estandarte goblin com caveira, worm
  segmentado rosa, cristal da vida em forma de coração e cristal de mana
  em forma de estrela, estrela caída.

Cores por material (tabela `CORES_MATERIAL`): platina cinza-azulada,
tungstênio cinza-esverdeado, chumbo ardósia, estanho cinza quente, cobre
laranja-marrom, ferro cinza, prata clara, ouro dourado, demonita roxa,
meteoro marrom-avermelhado, molten/hellstone laranja de lava, obsidiana
quase preta roxa, shadow roxo, necro osso, jungle verde, cobalto azul,
madeira marrom, pedra cinza — e cores próprias de itens nomeados (arco
demoníaco roxo, Minishark cinza-azulado, Space Gun ciano, etc.). Só cai
em cor por hash quem não tem material nem cor própria conhecida.

Exceções honestas (itens difíceis de representar em 32×32, ficaram mais
genéricos que os demais): **Aglet** (ponta de cadarço — virou cápsula
dourada), **Illegal Gun Parts** (peças soltas — silhueta de arma +
engrenagem), **Depth Meter** (medidor — mostrador genérico), **Purification/
Vile Powder** e **sementes** (saquinhos parecidos, diferenciados pela cor
do conteúdo), **Tattered Cloth** e **Leather** (pedaços de pano/couro),
**Rotten Chunk** (bola de carne), **Worm Food/Cursed Stuffing** (comida de
invocação, forma aproximada), **paredes** (painel escuro do material —
menos marcantes que o bloco correspondente) e **hamaxes** (cabeça dupla
picareta+machado lê melhor ampliada que na grade). Nesses, o nome na tela
continua sendo a referência principal.

Conferência visual: `mockups/resultado/folha_icones.png` — amostra de 48
itens variados ampliados 4× sobre o fundo roxo escuro da grade, com nome
embaixo, para o Guigo aprovar o reconhecimento antes do teste no 3DS.

O pacote é substituível: se um dia houver permissão/licença clara para os
sprites oficiais, basta trocar os PNGs mantendo os nomes
`romfs/sprites/NNNN.png` e regenerar o manifesto — o app não muda.

Tamanho: 420 PNGs ≈ 1,7 MB soltos, **~200 KB** no `tools/sprites.zip`.
Leve para o Old 3DS se o app decodificar **sob demanda** (só o item
selecionado + vizinhos), sem carregar os 420 na RAM.

## Fontes

Consultadas em 2026-12-11 (busca web + leitura textual; nenhum download
em massa, nenhum repositório clonado/executado):

- Versão 3DS = PC 1.2.1 + pedaços 1.2.2–1.3.1; conteúdo pós-1.2.1
  (Duke Fishron, critters, pesca/isca, minecarts, poções de peixe):
  https://terraria.fandom.com/wiki/3DS_version
- IDs/nomes EN/internos e faixas por versão (1–234 lançamento, …,
  604–1613 = 1.2, 1725–1857 = 1.2.1, 3730–3769 = 1.3.2):
  https://terraria.fandom.com/wiki/Item_IDs
- Nomes pt-BR 1–200: https://terraria.fandom.com/pt/wiki/IDs_de_Item
- IDs negativos −48…−1: https://steamcommunity.com/sharedfiles/filedetails/?id=330006727
- maxStack old-gen/3DS: https://terraria.fandom.com/wiki/Items
- Exceções de explosivos: https://terraria.fandom.com/wiki/Dynamite e
  tabela de explosivos do archive (busca "Explosives Terraria Wiki Fandom")
- Exclusivos: https://terraria.fandom.com/pt/wiki/Canh%C3%A3o_de_ovos ,
  https://terraria.fandom.com/pt/wiki/Alma_da_corros%C3%A3o ,
  Recheio amaldiçoado (5064) e Zapinador (5075) nas páginas da wiki pt/en
- Cajados de gema 739/743: https://terraria.fandom.com/wiki/Gems
- Worm 2002: página "Worm" da wiki EN (busca "Worm Terraria Wiki")
- Tinturas fora do 3DS: FAQ de lançamento (GoNintendo/Siliconera,
  "Terraria 3DS includes all the content from 1.2 with the exception of Dyes")
- Licença do texto da wiki vs. assets da Re-Logic:
  https://terraria.fandom.com/wiki/Terraria_Wiki:Copyrights e
  https://terraria.fandom.com/wiki/Terraria_Wiki:Rules

Fatos (IDs, nomes, números de empilhamento) são dados de referência; o
texto deste documento e os ícones são originais do projeto.

## Como integrar (sem alterar Makefile/build.yml/main.c nesta entrega)

Estado atual: o `Makefile` já tem `ROMFS := romfs` e passa
`--romfs=$(CURDIR)/$(ROMFS)` ao 3dsxtool; o RSF monta o romfs do `.cia`
pelo diretório. Ou seja, **o que estiver em `romfs/sprites/` já entra no
`.3dsx` e no `.cia`** — os 420 PNGs já estão lá. O comentário do Makefile
que fala em "1.025 PNGs 96x96" é de outro projeto e está desatualizado
para este: aqui são **420 PNGs 32×32**.

Passos para quem for mexer no app/CI:

1. **CI (build.yml)** — antes do passo "Build 3DSX e SMDH", extrair o
   pacote e verificar a contagem (falhar o build se divergir):
   ```yaml
   - name: Extrair e verificar sprites
     run: |
       set -e
       python3 -m zipfile -e tools/sprites.zip romfs
       test "$(ls romfs/sprites/*.png | wc -l)" = "420"
       python3 tools/verificar_sprites.py
   ```
   Atenção: o cache atual usa `path: tools` (ferramentas bannertool/
   makerom). Extrair **depois** da restauração do cache, como acima, para
   um `sprites.zip` antigo do cache nunca sobrescrever o do repositório;
   o ideal futuro é estreitar o cache para os dois binários.
   (O verificador precisa de Pillow; se a imagem do CI não tiver,
   `pip install pillow` no mesmo passo ou manter só o `test` de contagem.)
2. **main.c** — trocar `#include "itens.h"` por `#include "itens_gerados.h"`
   e adaptar: `ITENS`→`ITENS_GERADOS`, `NUM_ITENS`→`NUM_ITENS_GERADOS`
   (420), campos `nome/categoria/maxStack` iguais, mais `id`, `nome_en`,
   `nome_interno`, `injetavel`, `vitrine`, `sprite`.
   Categorias novas: a lista `CATEGORIAS` precisa virar
   `{"Todas","Ferramentas","Armas","Blocos","Pocoes","Material","Equipamentos","Diversos"}`
   (note: "Poco" vira "Pocoes" e entra "Equipamentos").
   Item com `vitrine=1`: mostrar igual aos demais, só com contorno
   vermelho no quadro (sem texto marcando), e nunca permitir
   quantidade/injeção.
3. **Desenhar o ícone** — o citro2d não carrega PNG direto. Opções:
   (a) decodificar o PNG 32×32 sob demanda com um decoder de arquivo
   único (ex.: stb_image, domínio público/MIT) e subir textura só do item
   selecionado (+ cache pequeno dos vizinhos) — recomendado para o
   Old 3DS; (b) pré-converter para atlas `.t3x` com tex3ds no build.
   Caminho do arquivo: campo `sprite` já vem como `romfs:/sprites/NNNN.png`,
   onde NNNN é o **índice** (1…420), não o ID do item (IDs negativos e
   exclusivos 5xxx não servem como nome de arquivo).
4. **Regenerar** após qualquer mudança de dados:
   `python3 tools/gerar_itens.py && python3 tools/verificar_sprites.py`
   e commitar juntos `data/itens.csv`, `source/itens_gerados.h`,
   `romfs/sprites/` e `tools/sprites.zip`.

## Limitações desta entrega

- Subconjunto validado (420), não o catálogo completo do 3DS (~1.9 mil+).
- 206 itens sem nome pt-BR confirmado (exibem EN).
- maxStack por regra geral + exceções pontuais; itens marcados com
  confiança média/baixa precisam de conferência no jogo real.
- Ícones originais de identificação, não os sprites oficiais.
- `injetavel=0` em tudo até o formato do save ser confirmado.
- Nada foi compilado nem testado em 3DS real nesta entrega (só sintaxe do
  header com gcc e verificação dos arquivos).
