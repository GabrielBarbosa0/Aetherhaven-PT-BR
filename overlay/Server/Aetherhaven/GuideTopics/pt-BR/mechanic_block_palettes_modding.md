---
name: Paletas de blocos para modders
description: Adicionar paletas de blocos de outro mod
author: Hexvane
---

# Paletas de blocos para modders

Outros mods podem desbloquear e remapear looks para seus próprios blocos. Aetherhaven mescla todos os JSON em `Server/Aetherhaven/BlockPalettes/` de todos os pacotes de ativos.

## Caminho fácil: remapear grupos

Envie um arquivo JSON em seu pacote, por exemplo `Server/Aetherhaven/BlockPalettes/mymod_walls.json`:

```json
{
  "remapGroups": [
    {
      "id": "meumod_walls",
      "categoria": "paredes",
      "variantes": [
        {
          "id": "paredes_mymod_oak",
          "displayName": "Carvalho",
          "iconBlockId": "MyMod_Oak_Wall",
          "blockPrefix": "MyMod_Oak_Wall"
        },
        {
          "id": "paredes_mymod_birch",
          "displayName": "Bétula",
          "iconBlockId": "MyMod_Birch_Wall",
          "blockPrefix": "MyMod_Birch_Wall"
        }
      ]
    }
  ]
}
```

Cada variante se torna um item desbloqueável da Paleta de Blocos. Quando um jogador escolhe Birch, qualquer bloco cujo id comece com `MyMod_Oak_Wall` é reescrito no mesmo texto final em `MyMod_Birch_Wall`.

Exemplos:

- `MyMod_Oak_Wall` → `MyMod_Birch_Wall`
- `MyMod_Oak_Wall` → `MyMod_Birch_Wall`
- `MyMod_Oak_Wall` → `MyMod_Birch_Wall`

Use o prefixo compartilhado mais longo possível para que as peças relacionadas permaneçam agrupadas. Os blocos alvo ausentes são deixados sozinhos.

As categorias podem ser existentes (`walls`, `trunks`, `planks`, `cobble`, `bricks`, `cloth`, `roofs`, `cloth_roofs`, `windows`) ou um novo ID de sua preferência.

## Adicionando looks que seguem a nomenclatura vanilla

Se seus blocos já correspondem à nomenclatura de Aetherhaven (por exemplo, mais espécies `Wood_*_Planks`), você pode listá-los em `categories` com um `familyKey` e pular grupos de remapeamento:

```json
{
  "categorias": [
    {
      "id": "pranchas",
      "paletas": [
        {
          "id": "planks_mymod_cedar",
          "displayName": "Cedro",
          "familyKey": "MeuModCedar",
          "iconBlockId": "Wood_MyModCedar_Planks"
        }
      ]
    }
  ]
}
```

Uma paleta `bricks` também pode apontar para um conjunto de metal. Use `"familyKey": "metal:<Set>"`, por exemplo `metal:Goblin_Iron`, e cada formato de tijolo é trocado pelo mesmo formato de `Metal_<Set>` (bloco, liso, ornamentado, decorativo, meio, meio liso e escadas). Formas que o conjunto metálico não possui, como paredes, vigas e pilares, ficam de lado. Os telhados metálicos estão listados em `roofs` com `"familyKey": "metal_roof:<Set>"`.

## API Java

Após o carregamento do Aetherhaven, registre-se na configuração do plugin:

```java
AetherhavenPlugin ah = AetherhavenPlugin.get();
if (ah == nulo) {
  retornar;
}
Catálogo BlockPaletteCatalog = ah.getBlockPaletteCatalog();
catalog.registerRemapGroup(
  BlockPaletteRemapGroup.builder("mymod_walls", "paredes")
    .variant("walls_mymod_oak", "Carvalho", "MyMod_Oak_Wall", "MyMod_Oak_Wall")
    .variant("walls_mymod_birch", "Bétula", "MyMod_Birch_Wall", "MyMod_Birch_Wall")
    .construir()
);
```

Você também pode chamar `catalog.register(new BlockPaletteDefinition(...))` para uma única paleta.

## Dando e desbloqueando

As listas desbloqueadas são por cidade. Os jogadores usam o item Block Palette ou os hosts criativos podem executar `/ah palette give <paletteId>`.
