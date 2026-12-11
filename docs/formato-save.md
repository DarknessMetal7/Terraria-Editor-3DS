# Formato do save do Terraria 3DS — pesquisa e plano de validação

**Projeto:** Terraria Editor 3DS (por DarknessMetal7)
**Data da pesquisa:** 2026-12-11
**Estado:** leitura/escrita **não liberadas**. Este documento separa fato
confirmado, inferência forte, hipótese e desconhecido. Nenhum offset, chave
ou algoritmo de escrita é afirmado sem evidência.

> **Resumo honesto:** sabemos *onde* o save mora (extdata do título, com
> arquivos de personagem de extensão `.p` e um arquivo `/terrabf.bin`
> referenciado pelo editor antigo), sabemos que um editor de 2016
> (TerraInveditThreedee) editava inventário principal, bolsa de moedas e
> caixa de munição mexendo em três campos por slot (quantidade, ID do item
> e modificador/prefixo), e sabemos que ele falava em "descriptografar o
> inventário antes". **Não sabemos** o layout interno do arquivo `.p`, nem
> o algoritmo de criptografia/checksum/compressão (se houver), nem os
> offsets. Isso só se resolve com amostras reais controladas (plano na
> seção 8). Até lá, o app continua sem ler nem escrever save — de propósito.

---

## 1. Método

1. Leitura do contexto do projeto (`README.md`, `Makefile`, `source/main.c`)
   e da nota de viabilidade `research_notes/novas-ideias-homebrew-20261208.md`.
2. Pesquisa em fontes públicas (GameBrew, GBAtemp, 3dbrew, wiki do Terraria,
   documentação de formatos do PC/mobile para contraste). URLs na seção 10.
3. Análise **estática** do pacote enviado pelo usuário
   (`TerraInveditThreedee_0_yzqo.zip`), extraído em `/tmp`: hashes, tamanhos,
   cabeçalhos, strings ASCII/UTF-16, constantes numéricas e presença/ausência
   de tabelas conhecidas (S-box de AES, tabela CRC32, chave do `.plr` do PC).
   **Nenhum binário foi executado**, nenhum repositório foi clonado/compilado
   e nenhum código foi descompilado ou reproduzido; o resumo abaixo é só de
   fatos de interoperabilidade observáveis (mensagens, caminhos, constantes).

### 1.1 Artefatos analisados

| Arquivo | Tamanho | SHA-256 |
|---|---|---|
| `TerraInveditThreedee.3dsx` | 327.504 bytes | `c31823e71e19ed5337ab1740b45e3b613249772401693e8da9e2e6ac1543bb8b` |
| `TerraInveditThreedee.cia` | 571.840 bytes | `67a53c70400ecb1e194dbd0bd03104b2ad706b71649507ae7c26299d5118de20` |
| `TerraInveditThreedee.smdh` | 14.016 bytes | `f11510a903d1f8448e647b7c89a76c6ff037e26ffaee26a6a2c2c49529c4c4f0` |

Datas internas dos arquivos no zip: `.3dsx`/`.cia` de 2016-11-24, `.smdh` de
2016-11-06 — coerente com a "última atualização 2016/11/24" do GameBrew.

---

## 2. O jogo e onde o save mora

### 2.1 Title IDs por região (fato confirmado por duas fontes independentes)

| Região | Title ID | Serial | Extdata (parte baixa) |
|---|---|---|---|
| Europa (EUR) | `000400000016A600` | CTR-BTEP | `000016a6` |
| América (USA) | `000400000016A900` | CTR-BTEE | `000016a9` |
| Japão (JPN) | `0004000000193500` | CTR-BTEJ | `00001935` (inferido, ver abaixo) |

Fontes: lista de títulos (Renascene) e tópico de mod no GBAtemp citando os
três IDs por região. O extdata EUR `000016a6` e USA `000016a9` também são
citados diretamente no tópico do TerraInveditThreedee ("export the 000016a6
extdata on EUR, or 000016a9 extdata on USA") e num tópico de hex-editing do
extdata `000016a9`. O extdata japonês `00001935` é **inferência** pelo padrão
(parte baixa do Title ID); não foi confirmado em fonte nem no binário (a
constante `0x1935` não aparece no `.3dsx`, ver seção 4.3).

Não há versão brasileira própria conhecida: o Brasil usa, em geral, o título
USA. **A região do Guigo precisa ser confirmada com o Title ID real do
console dele antes de qualquer teste** (Checkpoint/FBI mostram o ID).

### 2.2 Extdata, não savedata comum (fato confirmado)

- O save do Terraria 3DS fica no **extdata** do título, não no savedata
  padrão. Relatos de 2015 ("Save data seems to be saved in ExtData"), o uso
  de JKSM/Checkpoint na aba "extra data", e o próprio editor antigo
  ("Searching for Terraria extdata...") confirmam.
- Consequência prática: copiar a pasta crua `extdata/000016a6` de um console
  para outro **não funciona** (o jogo diz que está corrompido), porque os
  arquivos do cartão SD são criptografados por console. Backup/restore tem
  que passar por Checkpoint/JKSM (que descriptografam via serviço FS), como
  nos outros projetos.
- Checkpoint guarda backups de extdata em
  `sdmc:/3ds/Checkpoint/extdata/<unique id> <título>/` e usa a tecla X para
  alternar entre savedata e extdata (GameBrew/wiki de exportação de saves).

### 2.3 Arquivos dentro do extdata (fato + hipótese)

- **Fato (relato de compartilhamento de saves):** o backup de extdata contém
  **2 arquivos** (no caso relatado) com extensões **`.p`** (personagem) e
  **`.w`** (mundo), e é esses arquivos que se copia/restaura via JKSM.
  O número exato varia com quantos personagens/mundos existem (até 3 de cada).
- **Fato (strings do editor antigo):** ele varre o diretório do savedata
  procurando arquivos com sufixo **`.p`** (`"[MAIN] Scanning savedata
  directory"` + string `.p` adjacente) — ou seja, o escopo dele era o
  arquivo de personagem, igual ao nosso escopo (inventário do personagem).
- **Fato (string do editor antigo):** existe uma referência ao caminho
  **`/terrabf.bin`** na raiz do extdata. **Desconhecido:** a função desse
  arquivo (índice? metadados? backup?). Nenhuma fonte pública encontrada
  documenta o `terrabf.bin`; a busca web pelo nome não retornou nada útil.
  Não devemos mexer nele sem amostra real que mostre quando ele muda.
- **Hipótese:** nomes dos arquivos `.p`/`.w` provavelmente são derivados de
  slot/nome do personagem/mundo; só a listagem real do extdata do Guigo
  confirma.

### 2.4 O que o save **não** é

- Não é o `.plr` do PC. O `.plr` (PC e mobile/console 1.3+) é AES-128-CBC
  com chave fixa conhecida (`h3y_gUyZ` em UTF-16LE, chave = IV), inventário
  de 58 slots (50 principais + 4 moedas + 4 munição), campos ID/quantidade/
  prefixo por slot. Isso está bem documentado — mas vale para PC/1.3+.
  A versão 3DS é da linha console/mobile **antiga** (pré-1.3, conteúdo
  ~1.2.x), com formato diferente e não documentado publicamente.
- Evidência negativa no binário antigo: a chave `h3y_gUyZ` (ASCII e UTF-16LE)
  **não** aparece no `.3dsx`, nem a S-box/inversa do AES, nem tabela CRC32
  padrão, nem strings de zlib/inflate/deflate. Isso **não prova** ausência de
  criptografia (tabelas podem ser geradas em tempo de execução ou o algoritmo
  pode ser outro), mas enfraquece a hipótese "é o mesmo AES do PC".

---

## 3. Prior art: TerraInveditThreedee (sono / MarcusD)

### 3.1 Fatos de fontes públicas

- Autor "sono (MarcusD)", versão **0.1_C15**, última atualização
  **2016/11/24**, licença "Mixed" (GameBrew). É um port do
  **TerraInveditDroid** (Android), do mesmo autor.
- Editava: inventário principal, **bolsa de moedas** (coin pouch) e **caixa
  de munição** (ammo case). Permitia inserir até itens inexistentes no jogo.
- Não validava se o modificador cabia no item; o próprio jogo "corrige" o
  modificador para outro (geralmente pior) ao carregar.
- Apagar pelo jogo um personagem editado podia travar/reiniciar o console
  (mas apagava). Itens de desenvolvedor somem com o tempo.
- Salvamento: segurar Start + tocar a tela; sair com Select. Sair pelo HOME
  durante a edição fazia o Terraria travar ao salvar (o autor removeu o
  build CIA numa versão justamente por isso; o nosso zip tem `.cia`, então
  é de uma versão que ainda o incluía ou de rebuild posterior).
- Busca dinâmica do extdata: funcionava com jogo em NAND, cartão SD ou
  gamecart ("goatwait"); versões antigas só procuravam a região do console,
  a v0.1_C10 removeu o bloqueio de região. Suporte a cartucho e digital.
- Nomes/IDs de itens vieram da versão mobile (extraídos com script Lua na
  época do TerraInveditDroid); o autor avisou que **alguns IDs mudaram na
  versão 3DS**, então o mapeamento nome↔ID pode estar errado em parte dos
  itens. Exemplo relatado: ID 3017 (Flower Boots no wiki) aparecia como
  `ITEMNAME[3017]` no jogo — ou seja, ID de wiki ≠ garantia no 3DS.
- Item desconhecido era exibido como `*Unknown Item* (0A71)` (exemplo com
  Truffle Worm, ID 2673 = 0x0A71, inacessível legitimamente no 3DS por bug).
- O código-fonte já foi público ("all my public projects are opensoos"), mas
  o repositório não está mais acessível (404 na pesquisa anterior) e nenhuma
  documentação de formato sobreviveu nas fontes encontradas. O site do autor
  ainda lista os projetos Android (TerraInveditDroid/Reborn/Rootless), que
  "suportam descriptografia do save" no mobile antigo — reforça que a linha
  mobile/console antiga tinha alguma camada de criptografia própria.
- Compatibilidade: pode não funcionar no Homebrew Launcher moderno
  (Rosalina); era da época dos *hax antigos. **Não devemos depender de
  executar esse binário** no console do Guigo; ele serve só como evidência.

### 3.2 O que isso prova e o que não prova

Prova: o formato é editável em homebrew, o inventário é alcançável via
extdata, e três campos por slot bastam para a edição (ID, quantidade,
modificador). Não prova: offsets, tamanhos de campo, endianness, checksum,
algoritmo de criptografia, nem que os IDs da tabela dele estejam certos
para o 3DS.

---

## 4. Análise estática do pacote (sem executar nada)

### 4.1 `.smdh` (metadados)

- Título curto/longo em todos os 16 idiomas: `TerraInveditThreedee` /
  `Terraria3DS inventory editor`; autor: `MarcusD`. Sem flags especiais
  nos settings (região/idade zerados).

### 4.2 `.cia`

- Cabeçalho CIA padrão; contém um NCCH com product code `CTR-P-JTIP`
  (código genérico de homebrew da época, não é o do Terraria), exefs com
  `.code`/`banner`/`icon`. As mesmas strings do `.3dsx` aparecem dentro
  (ex.: `/terrabf.bin`, `MarcusD`, `fs:USER`), ou seja, é o mesmo programa
  empacotado para instalação. Nada de novo sobre o formato do save.

### 4.3 `.3dsx` — strings e constantes relevantes

Cabeçalho 3DSX válido (magic `3DSX`, segmentos code/rodata/data). Entropia
geral ~5,6 bits/byte (código + tabelas de texto, sem blob obviamente
criptografado embutido). Strings relevantes (offsets no arquivo):

**Acesso ao extdata / FS:**
- `0x48358` `[MAIN] Searching for Terraria extdata...`
- `0x48386` `Can't find any Terraria savedata!` + pedido para abrir o HANS e
  enviar o "Current title" (é assim que ele coletava Title IDs de regiões
  que não conhecia — explica a ausência do ID japonês).
- `0x48428` `[MAIN] Scanning savedata directory`, `0x4844c` `.p`,
  `0x48450` `[MAIN] File scanning complete`
- `0x48348` `/terrabf.bin` (única ocorrência; vizinha de `Hello!` e `rb`,
  o que sugere abertura de arquivo para leitura — função desconhecida)
- Série `[EXTFS] ...`: `Can't open extdata: %08X`, `OpenFileDirectly error`,
  `GetSize error`, `Can't read file`, `File sizes differ! %lu | %llu`,
  `Can't open directory`, `Can't scan directory`, `Can't write to file`,
  `Size doesn't match! %d || %d`, `Can't flush file contents`.
  → Leitura/escrita via serviço FS (`fs:USER`, também presente), com
  conferência de tamanho e flush explícito. `OpenFileDirectly` é o caminho
  clássico para abrir arquivo em archive de extdata de outro título.
- Constantes numéricas: `0x000016A9` (USA) em `0x46DC8` e `0x000016A6`
  (EUR) em `0x46DCC`, consecutivas na seção de dados — coerente com uma
  tabelinha de extdata IDs conhecidos (USA/EUR). `0x1935` (JPN) **ausente**.

**Fluxo de edição:**
- `0x484B7` `TerraInveditThreedee`, `v0.1_C15`, `by MarcusD`
- `0x484F8` `You have a savefile version (0x%02X) that hasn't yet been
  tested (because the update wasn't even out...)` → o arquivo de personagem
  tem um **byte de versão** que o editor lia e comparava com versões
  conhecidas. Valor esperado: desconhecido.
- `It's not recommended to mess with your savefile before backing it up
  first!` / `Press [B] to go back, Press [Y] to view the inventory's
  contents, or Press [X] to decrypt the inventory beforehand`
  → "descriptografar o inventário antes" era uma ação explícita e opcional
  na tela do arquivo. Hipóteses: (a) o inventário no `.p` é criptografado/
  ofuscado e o editor precisava reverter isso para mostrar/editar, gravando
  de volta no mesmo estado; (b) "decrypt" era uma etapa de preparação que
  deixava o arquivo em estado editável/legível. Sem amostra, não dá para
  distinguir — e é exatamente o ponto que o plano da seção 8 resolve.
- Seções editáveis: `> Main inventory`, `> Coin pouch`, `> Ammo case`.
- Campos por slot, com rótulos `[COUNT]`, `[ITEM ID]`, `[MODIFIER]` e
  exibição em decimal (`10: %5i %5i %3i`) e hexadecimal
  (`16: %5X %5X %3X`); linha do item: `%5ix %s%s (%04X)` =
  quantidade × modificador+nome (ID em hex de 4 dígitos) e
  `* unknown item *` para ID fora da tabela.
  → O ID é tratado como valor de até 16 bits na exibição (`%04X`); não prova
  que o campo no arquivo tenha 2 bytes (pode ser maior e só exibido assim).
- Salvamento com confirmação física: `Touch the screen while holding
  [START] to confirm saving`, `Saving file, please wait`.
- `[Start] Create keyfile if doesn't exists` + formato `%016llX` no
  seletor de arquivos. **Desconhecido:** que "keyfile" é esse (provavelmente
  relacionado ao acesso ao título/extdata na época dos *hax, não ao formato
  do Terraria). Não usar como evidência de criptografia do save.

**Tabelas embutidas:**
- **Nomes de itens:** sequência contínua a partir de `0x29388`:
  `* Empty *`, `Iron Pickaxe`, `Dirt Block`, `Stone Block`,
  `Iron Broadsword`, ... — a ordem clássica de IDs do Terraria (ID 1 =
  Iron Pickaxe etc.), totalizando **3.590 nomes** (incluindo o vazio, ou
  seja, IDs 0–3589 se a tabela for densa), terminando em itens de evento/
  mobile (`Turkey feather`, `Roman candle`, `Zapinator`). Coerente com a
  origem mobile da tabela e com o aviso do autor de que IDs podem divergir
  no 3DS. Há ainda uma listinha separada de 48 nomes (ferramentas de
  Platina/Tungstênio/Chumbo/Estanho/Cobre/Prata/Ouro e Phasesabers) em
  `0x45AB9` — função desconhecida (talvez nomes alternativos/gerados).
- **Modificadores (prefixos):** 83 nomes a partir de `0x47FB0`, de `Large `
  até `Mythical `, incluindo duplicatas desambiguadas com sufixo `2`
  (`Hasty2`, `Deadly2`, `Quick2`) e `*InvalidBuff*` logo após a tabela.
  Inferência forte: índice da tabela = ID do prefixo (1 = Large ...), no
  padrão do Terraria; os `2` indicam mesmo nome com IDs diferentes
  (ex.: prefixo de arma vs. de acessório). Não confirmado contra o 3DS.

**Ausências relevantes (evidência negativa fraca):** sem chave do `.plr` do
PC, sem S-box de AES, sem tabela CRC32, sem strings zlib/inflate/deflate,
sem nomes de algoritmos. Se há criptografia no `.p`, ou ela é simples
(XOR/fluxo), ou usa tabelas geradas em execução, ou serviço do sistema.

---

## 5. Tabela fato / inferência / hipótese / desconhecido

| # | Afirmação | Nível | Base |
|---|---|---|---|
| 1 | Save fica no extdata do título (EUR `000016a6`, USA `000016a9`) | **Fato** | GBAtemp (autor + usuários), strings do binário, constantes `0x16A6/0x16A9` |
| 2 | Title IDs EUR/USA/JPN = `...16A600/...16A900/...193500` | **Fato** | Duas fontes independentes |
| 3 | Extdata JPN = `00001935` | Inferência forte | Padrão parte-baixa; sem confirmação direta |
| 4 | Personagem = arquivo `.p`, mundo = `.w`, dentro do extdata | **Fato** | Relato de compartilhamento + varredura `.p` no binário |
| 5 | Existe `/terrabf.bin` no extdata | **Fato** (existência) | String única no binário |
| 6 | Função do `terrabf.bin` | **Desconhecido** | Nenhuma fonte |
| 7 | Inventário editável: principal + moedas + munição; campos quantidade/ID/modificador | **Fato** | GameBrew + strings/rótulos do binário |
| 8 | Arquivo `.p` tem byte de versão lido pelo editor | **Fato** | String `savefile version (0x%02X)` |
| 9 | Valor esperado do byte de versão / seu offset | **Desconhecido** | — |
| 10 | Inventário precisa de "descriptografia" prévia para editar | **Fato** (a ação existia) | String da UI + "savefile decryption" no projeto Android irmão |
| 11 | Algoritmo/chave dessa criptografia | **Desconhecido** | Sem AES/CRC/zlib evidentes no binário |
| 12 | Layout do `.p` (offsets, tamanhos, endianness, nº de slots) | **Desconhecido** | Nenhuma fonte; só amostra real resolve |
| 13 | Checksum/compressão no `.p` | **Desconhecido** | Idem |
| 14 | Tabela de nomes do editor antigo = ordem de IDs, origem mobile, 3.590 nomes | **Fato** (tabela) | Strings sequenciais no binário |
| 15 | IDs da tabela batem 1:1 com o jogo 3DS | **Hipótese fraca / provavelmente falsa em parte** | Autor avisou divergências; caso Flower Boots 3017 |
| 16 | Prefixos: 83 nomes, índice = ID do prefixo | Inferência forte | Ordem clássica + duplicatas `2` |
| 17 | Formato 3DS ≠ `.plr` do PC (AES `h3y_gUyZ`) | **Fato** (linhas diferentes) + evidência negativa | Documentação PC/mobile 1.3+ vs. era 1.2 do 3DS; chave ausente no binário |
| 18 | Copiar extdata cru entre consoles falha; precisa Checkpoint/JKSM | **Fato** | Relato de erro "corrupted" + criptografia por console do SD |
| 19 | Editor antigo pode não rodar no HBL/Rosalina moderno | **Fato** (relato) | GameBrew, seção Compatibility |
| 20 | "Keyfile" do seletor de arquivos | **Desconhecido** | String isolada; provável resquício de *hax |

---

## 6. Modelo de acesso ao extdata (para o nosso app, quando liberado)

Sem inventar API além do documentado no 3dbrew e do padrão dos nossos
projetos:

1. **Detectar a região** pelo que existir no console: tentar abrir o
   extdata dos IDs conhecidos (USA `0x16A9`, EUR `0x16A6`, JPN `0x1935`
   como candidato a confirmar) e usar o que responder; se mais de um
   existir, deixar o usuário escolher mostrando o Title ID. Nunca assumir
   região pelo idioma do console (foi o erro das versões antigas do editor).
2. **Abrir o archive de extdata** via serviço FS (`fs:USER`), no mesmo
   espírito do `OpenFileDirectly` que o editor antigo usava, listando o
   diretório raiz e procurando arquivos `.p`. Apps comuns só montam o
   próprio extdata; montar o de outro título exige as permissões certas no
   exheader/CIA e/ou o ambiente Rosalina — **ponto a validar no build real**
   (é o mesmo tipo de acesso que Checkpoint/JKSM exercem). Se o `.3dsx` não
   conseguir, o caminho seguro é: usuário faz backup do extdata no
   Checkpoint, nosso app edita os arquivos já descriptografados na pasta do
   Checkpoint no SD, e o usuário restaura pelo Checkpoint. Esse fluxo
   "via Checkpoint" é o plano B e também o mais seguro para os primeiros
   testes, porque o restore é uma ferramenta conhecida.
3. **Backup antes de qualquer escrita**: cópia integral do extdata (ou da
   pasta do Checkpoint) com data/hora no SD + conferência de tamanhos e
   hashes; só escrever depois que o backup for relido e conferido.
4. **Escrita mínima e verificada**: alterar só os bytes dos slots escolhidos,
   reler o arquivo, comparar com o esperado, flush/close explícitos; em
   qualquer divergência, restaurar o backup e abortar com mensagem em pt-BR.
5. **Nunca** escrever fora do extdata do Terraria, nunca tocar em
   `terrabf.bin` ou nos `.w` (mundos) sem entender a função deles, e nunca
   no personagem principal antes do ciclo completo em personagem descartável.

Pseudocódigo do contrato (só entra em código após a validação da seção 8):

```
detectar_extdata(): para cada id em [0x16A9, 0x16A6, 0x1935?]:
    se abrir_archive_extdata(id) ok: registrar candidato
se nenhum: erro pt-BR "Terraria não encontrado" (sem escrever nada)
listar arquivos .p do extdata; usuário escolhe o personagem
backup integral + verificação (hash/tamanho)   // obrigatório
ler .p; validar: tamanho esperado, byte de versão conhecido,
    slots decodificam para IDs/quantidades plausíveis
se validação falhar: abortar sem escrever
aplicar edição só nos slots escolhidos (ID válido no 3DS,
    quantidade <= máximo do slot, modificador válido p/ o item)
recalcular checksum/criptografia SE o formato exigir (a descobrir)
escrever, flush, reler e comparar byte a byte com o esperado
se divergir: restaurar backup e avisar
```

---

## 7. Riscos

- **Corrupção do personagem/mundo:** bytes errados (ID de outra versão,
  quantidade acima do máximo, prefixo inválido, checksum não recalculado)
  podem fazer o jogo recusar/corrigir/apagar o personagem; há relato de
  travamento ao apagar personagem editado. Mitigação: personagem
  descartável + backup Checkpoint + escrita mínima verificada.
- **IDs errados:** a tabela mobile/wiki diverge do 3DS em parte dos itens.
  Regra do usuário: só item que existe de verdade no 3DS, na quantidade que
  o jogo aceita; o resto é vitrine. A lista final de IDs precisa ser
  validada no jogo real (seção 8, passo de conferência de IDs).
- **Região errada:** editar o extdata de outra região (ou de outro jogo com
  ID parecido) é o erro clássico. Mitigação: mostrar Title ID/região e
  confirmar com o usuário; recusar se ambíguo.
- **Estado "descriptografado":** se o editor antigo deixava o arquivo num
  estado intermediário, gravar no estado errado pode quebrar o save mesmo
  com offsets certos. Só as amostras antes/depois mostram isso.
- **`terrabf.bin` desconhecido:** se ele indexa os personagens, editar um
  `.p` sem atualizar o índice pode dessincronizar. Observar se ele muda
  entre amostras; se mudar, entender antes de escrever.
- **Compatibilidade de acesso:** o caminho de 2016 (*hax/HANS) não é o de
  hoje (Luma/Rosalina). O acesso ao extdata de outro título precisa ser
  provado no nosso build; o fluxo via Checkpoint é o fallback seguro.
- **Dados pessoais:** nome do personagem pode aparecer em claro ou no nome
  do arquivo. Nas amostras para análise, usar personagem descartável com
  nome neutro (ex.: `TESTE`) e nunca compartilhar o extdata principal.

---

## 8. Plano exato de validação com save real

Objetivo: descobrir layout/criptografia/checksum do `.p` **sem risco** para
o personagem principal, com amostras mínimas e comparáveis.

### 8.1 Preparação (Guigo, no 3DS)

1. Confirmar a região/Title ID do Terraria instalado (Checkpoint ou FBI) e
   anotar. Fazer **backup completo do extdata atual** no Checkpoint
   (tecla X = extdata) com nome `ORIGINAL-AAAAMMDD` e guardar cópia fora do
   SD se possível. Esse backup não se apaga.
2. No jogo, criar um **personagem descartável** chamado `TESTE` (nome
   neutro, sem dados pessoais) e, se houver slot, um mundo descartável.
   Entrar no mundo uma vez, salvar e sair pelo menu do jogo.
3. A partir daqui, cada amostra é: (a) fazer a ação indicada no jogo,
   (b) salvar e sair, (c) backup do extdata no Checkpoint com o nome da
   amostra, (d) anotar o que foi feito. Não abrir o personagem principal
   entre as amostras.

### 8.2 Amostras pedidas (nesta ordem)

| Amostra | Ação no jogo antes do backup | O que ela revela |
|---|---|---|
| `A0-base` | Personagem `TESTE` recém-criado, inventário inicial padrão | Tamanho do `.p`, cabeçalho, byte de versão, inventário inicial conhecido |
| `A1-reabrir` | Abrir o `TESTE`, não mudar nada, salvar e sair | Quais bytes mudam sozinhos (timestamp/contadores/checksum) |
| `B1-um-item` | Colocar **1 Dirt Block** num slot vazio conhecido (anotar o slot, ex.: primeiro slot livre da hotbar) | Offset/forma do slot: ID + quantidade |
| `B2-dois` | Mudar esse mesmo slot para **2 Dirt Blocks** | Campo de quantidade isolado |
| `B3-troca` | Trocar o slot para **1 Stone Block** | Campo de ID isolado (Dirt=2, Stone=3 na ordem clássica — confirmar) |
| `C1-moeda` | Colocar moedas na bolsa (ex.: 1 Copper Coin no slot de moedas) | Região da bolsa de moedas |
| `D1-municao` | Colocar flechas na caixa de munição | Região da caixa de munição |
| `E1-prefixo` | Se possível, obter um item com prefixo conhecido no inventário (anotar item + prefixo) | Campo de modificador |
| `F1-nome` | (Opcional, depois) criar outro personagem `TESTE2` | Como o nome é gravado; se o `terrabf.bin` muda |

Em todas: guardar a **listagem completa dos arquivos** do backup (nomes e
tamanhos), incluindo `terrabf.bin` e `.w`, mesmo sem mexer neles.

### 8.3 Como comparar (análise, sem expor dados pessoais)

- Trabalhar só com as amostras do personagem `TESTE`; o backup `ORIGINAL`
  fica com o Guigo e não é enviado.
- Para cada par de amostras: tamanhos, SHA-256, diff de bytes (offsets que
  mudaram), e busca por padrões conhecidos (ID/quantidade em u8/u16/u32
  little/big-endian; nome `TESTE` em ASCII/UTF-16).
- `A0` vs `A1` isola ruído (bytes que mudam sem edição); `B1/B2/B3` isolam
  slot/quantidade/ID; se o diff for grande e espalhado (efeito avalanche),
  é sinal de criptografia/compressão — aí o próximo passo é estudar a
  transformação com pares conhecidos, **não** chutar algoritmo.
- Conferir em cada amostra se `terrabf.bin` e os `.w` mudaram (hash). Se o
  `terrabf.bin` mudar junto com o `.p`, ele entra no escopo de estudo antes
  de qualquer escrita.
- Registrar tudo numa tabela offset→significado com nível de confiança,
  atualizando a seção 5 deste documento.

### 8.4 Critérios para liberar a escrita (todos obrigatórios)

1. Layout do slot (ID, quantidade, modificador) identificado e reproduzido
   em pelo menos duas amostras independentes.
2. Byte de versão e tamanho esperado conhecidos; o app recusa qualquer
   arquivo fora do padrão validado (sem escrever nada).
3. Criptografia/checksum/compressão: ou comprovadamente ausentes, ou
   algoritmo reproduzido com ida-e-volta byte a byte idêntica numa amostra.
4. `terrabf.bin`: função entendida ou prova de que não precisa mudar ao
   editar o inventário (teste real de ida e volta).
5. Teste de ida e volta em personagem descartável: editar → jogo carrega,
   item aparece certo → salvar no jogo → backup novo confere → restaurar o
   backup anterior pelo Checkpoint e o jogo volta ao estado anterior.
6. IDs da lista do app validados no jogo 3DS real (amostra de IDs de cada
   categoria; item que não existir vira vitrine, nunca injetável).
7. Backup automático + verificação pós-escrita + restauração em falha
   implementados e testados antes de tocar no personagem principal.

Enquanto qualquer critério faltar: **escrita desativada**, como hoje.

---

## 9. Conclusão: bloqueio e o que resolve

Não há hoje um caminho seguro e bem fundamentado para ler/escrever o
inventário: falta o layout do arquivo `.p` e a natureza da
"descriptografia" citada pelo editor antigo. O bloqueio se resolve com as
amostras `A0`–`D1` da seção 8 (personagem descartável `TESTE`, backups de
extdata via Checkpoint, uma mudança por vez). Com elas, a análise de diff
diz em poucas horas se é texto/binário simples, ofuscado ou criptografado —
e aí sim dá para escrever o contrato de implementação com offsets reais.

---

## 10. Fontes

- GameBrew — TerraInveditThreedee 3DS (autor, versão, recursos, uso,
  compatibilidade): https://www.gamebrew.org/index.php?title=TerraInveditThreedee_3DS&
- GBAtemp — tópico do TerraInveditThreedee (extdata EUR/USA, IDs, avisos do
  autor): https://gbatemp.net/threads/terrainveditthreedee-terraria3ds-inventory-editor.409112/page-2
  e https://gbatemp.net/threads/terrainveditthreedee-terraria3ds-inventory-editor.409112/page-6
  e https://gbatemp.net/threads/terrainveditthreedee-terraria3ds-inventory-editor.409112/page-12
  e https://gbatemp.net/threads/terrainveditthreedee-terraria3ds-inventory-editor.409112/page-15
- GBAtemp — compartilhamento de saves (`.p`/`.w` via JKSM extdata):
  https://gbatemp.net/threads/share-your-terraria-game-saves.609230/
- GBAtemp — copiar extdata entre consoles falha (criptografia por console):
  https://gbatemp.net/threads/help-importing-terrarias-save-data-between-two-3ds.519465/
- GBAtemp — Title IDs por região (mod de música):
  https://gbatemp.net/threads/terraria-3ds-x-undertale-music-pack.623169/
- Renascene — lista de títulos 3DS (Title ID/serial por região):
  https://renascene.com/3ds/list/name/T
- Site do autor — TerraInveditDroid / Rootless / Reborn (descriptografia no
  mobile antigo): https://sono.9net.org/app/TerraInveditDroid/ ,
  https://sono.9net.org/prog/TerraInveditRootless/ ,
  https://sono.9net.org/app/TerraInveditDroid/new/
- 3dbrew — formato/permissões de extdata:
  https://www.3dbrew.org/w/index.php?title=Extdata&direction=prev&oldid=20558
- GameBrew — Checkpoint 3DS (pastas de backup de extdata):
  https://www.gamebrew.org/index.php?title=Checkpoint_3DS&direction=prev&oldid=15078
- Hacks Guide — exportar saves/extdata com Checkpoint:
  https://wiki.hacks.guide/wiki/3DS:Export_saves
- Contraste PC/mobile 1.3+ (`.plr` AES, 58 slots) — **não** aplicar ao 3DS:
  https://pkg.go.dev/gitlab.com/nicolaw/gopheria/player e
  https://yal.cc/r/terrasavr/doc/
- Contexto do projeto: `README.md` e
  `research_notes/novas-ideias-homebrew-20261208.md` (workspace).
