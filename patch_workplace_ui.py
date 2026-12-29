#!/usr/bin/env python3
"""Traduz textos de interface gravados no bytecode do sistema de locais de trabalho."""

from __future__ import annotations

import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE_JAR = ROOT / "original" / "Aetherhaven-5.0.4.jar"
OVERLAY = ROOT / "overlay"

REPLACEMENTS = {
    "com/hexvane/aetherhaven/diamondui/DialogueJob.class": {
        "com/hexvane/aetherhaven/villager/AetherhavenRoleLabels":
            "com/hexvane/aetherhaven/ptbr/PtBrRoleLabels",
        "Smelter": "Fundidor",
        "Blacksmith": "Ferreiro",
        "Armorer": "Armeiro",
        "Rancher": "Pecuarista",
        "Farmer": "Agricultor",
        "Mycologist": "Micologista",
        "Forager": "Coletor",
        "Miner": "Mineiro",
        "Builder": "Construtor",
        "Mason": "Pedreiro",
        "Alchemist": "Alquimista",
        "Herbalist": "Herbalista",
        "Crafter": "Artesão",
        "Leatherworker": "Coureiro",
        "Cook": "Cozinheiro",
        "Jeweler": "Joalheiro",
        "Salvager": "Recuperador",
        "Hauler": "Transportador",
        "Shopkeeper": "Lojista",
        "working on \u0001": "trabalhando em \u0001",
        "LV \u0001": "NV \u0001",
    },
    "com/hexvane/aetherhaven/diamondui/TalkLife.class": {
        # A tela tenta a chave de idioma e, em alguns fluxos, cai no rótulo
        # inglês da profissão. O adaptador preserva a chave e traduz o fallback.
        "com/hexvane/aetherhaven/villager/AetherhavenRoleLabels":
            "com/hexvane/aetherhaven/ptbr/PtBrRoleLabels",
        # Títulos aleatórios exibidos no cartão profissional de visitantes.
        "Tourist": "Turista",
        "Visitor": "Visitante",
        "Traveler": "Viajante",
        "Drifter": "Errante",
        "Wanderer": "Andarilho",
        "Wayfarer": "Caminhante",
        "Passerby": "Transeunte",
        "Nomad": "Nômade",
        "Roamer": "Vagante",
        "Pilgrim": "Peregrino",
        "Vagabond": "Vagabundo",
        "Sightseer": "Excursionista",
        "Newcomer": "Recém-chegado",
        "Stranger": "Forasteiro",
        "Rambler": "Caminhante",
    },
    "com/hexvane/aetherhaven/diamondui/ConstructionStyle.class": {
        "you have \u0001": "você tem \u0001",
    },
    "com/hexvane/aetherhaven/ui/UiMaterialLabels.class": {
        # O original força en-US ao resolver nomes de itens e tipos de recurso.
        "en-US": "pt-BR",
    },
    "com/hexvane/aetherhaven/ui/PlotConstructionPage.class": {
        # Idioma de reserva para fichas e mensagens da tela de construção.
        "en-US": "pt-BR",
        "Residents and needs": "Residentes e necessidades",
    },
    "com/hexvane/aetherhaven/ui/VillagerNeedsOverviewPage.class": {
        # "Townsfolk" também forma os seletores #FilterTownsfolk e não pode
        # ser traduzido no constant pool: isso gera #FilterMorador e desconecta.
        "Villager": "Aldeão",
    },
    "com/hexvane/aetherhaven/ui/PlotPlacementPage.class": {
        # Idioma de reserva para os textos do seletor de movimentação.
        "en-US": "pt-BR",
    },
    "com/hexvane/aetherhaven/ui/ProductionStoragePage.class": {
        # Esta tela monta vários rótulos diretamente no bytecode.
        # O adaptador também converte o ID interno da ferramenta em um nome pt-BR.
        "com/hexvane/aetherhaven/mastery/CoreVillagerMasteryService":
            "com/hexvane/aetherhaven/ptbr/PtBrProductionLabels",
        "Mastery \u0001 / 10\u0001 · Train through villager dialogue":
            "Maestria \u0001 / 10\u0001 · Treine pelo diálogo",
        "Output slot \u0001": "Espaço de saída \u0001",
        "This building needs its physical production setup. Stored resources remain available.":
            "Esta construção precisa da estrutura física de produção. Os recursos armazenados continuam disponíveis.",
        "Manage animals and food at the barn": "Gerenciar animais e ração no celeiro",
        "Paint it in the field plan": "Planejar no campo",
        "Gathered from the grove": "Coletado no bosque",
        "Waiting for the Miner": "Aguardando o mineiro",
        "No output": "Sem produção",
        "\u0001 being carried to storage": "\u0001 em transporte para o armazém",
        "\u0001 cells in the fields": "\u0001 células nos campos",
        "Vein returns in about \u0001s": "Veio retorna em cerca de \u0001 s",
        "\u0001 items awaiting delivery": "\u0001 itens aguardando entrega",
    },
    "com/hexvane/aetherhaven/workplace/NativeExcavation.class": {
        # Nomes de materiais exibidos no planejador de escavação.
        "en-US": "pt-BR",
    },
    "com/hexvane/aetherhaven/workplace/NativeWorkplaceRecipes.class": {
        # Nomes de ingredientes exibidos nas receitas dos locais de trabalho.
        "en-US": "pt-BR",
    },
    "com/hexvane/aetherhaven/workplace/WorkplacePreviewSystem$ToolHud.class": {
        "Build structures": "Construir estruturas",
        "Create workplace": "Criar local de trabalho",
        "Manage workplace": "Gerenciar local de trabalho",
        "Resize workplace": "Redimensionar local de trabalho",
        "Manage mineshafts": "Gerenciar galerias de mina",
        "Choose corner or workplace": "Selecionar canto ou local",
        "Cancel selection": "Cancelar seleção",
        "Use, or open workplace": "Usar ou abrir local",
        "Change mode": "Próximo modo",
        "Choose mode": "Menu de modos",
        "Find building work": "Localizar construção",
        "Hold to build": "Segurar para construir",
        "Use, or choose mode": "Usar ou escolher modo",
        "Open mine planner": "Abrir planejador da mina",
    },
    "com/hexvane/aetherhaven/workplace/WorkplaceToolState.class": {
        "Guide or assemble buildings. Choose a mode to manage workplaces.":
            "Oriente ou erga construções. Escolha um modo para gerenciar locais de trabalho.",
        "Choose the first ground corner.": "Escolha o primeiro canto no terreno.",
        "Select an existing Mining workplace to open its map. Create a new base around a Workbench using Create workplace mode.":
            "Selecione um local de mineração existente para abrir o mapa. Para criar uma nova base em torno de uma bancada, use o modo Criar local de trabalho.",
        "Choose an existing workplace.": "Escolha um local de trabalho existente.",
    },
    "com/hexvane/aetherhaven/workplace/WorkplaceToolInteraction.class": {
        "Selection cleared. Your saved workplaces are unchanged.":
            "Seleção desfeita. Seus locais de trabalho salvos não foram alterados.",
        "Choose ground inside a town you can manage.":
            "Escolha um terreno dentro de uma cidade que você possa gerenciar.",
        "Create a Mining workplace around a Workbench using Create workplace mode. Use its bench to plan tunnels.":
            "Crie um local de mineração em torno de uma bancada usando o modo Criar local de trabalho. Use a bancada para planejar os túneis.",
        "Look at ground or equipment inside a workplace on this floor.":
            "Mire no chão ou em um equipamento dentro de um local de trabalho neste andar.",
        "Keep the workplace in its own town.":
            "Mantenha o local de trabalho dentro da própria cidade.",
        "Choose ground below Y=315.": "Escolha um terreno abaixo de Y=315.",
        "Both corners must belong to the same town.":
            "Os dois cantos devem pertencer à mesma cidade.",
        "Select an area from 2 by 2 to 64 by 64 blocks.":
            "Selecione uma área entre 2 × 2 e 64 × 64 blocos.",
    },
}


def patch_class(data: bytes, replacements: dict[str, str], name: str) -> tuple[bytes, int]:
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError(f"Não é um arquivo .class válido: {name}")

    constant_pool_count = struct.unpack_from(">H", data, 8)[0]
    output = bytearray(data[:10])
    offset = 10
    index = 1
    changed: set[str] = set()

    while index < constant_pool_count:
        tag = data[offset]
        output.append(tag)
        offset += 1

        if tag == 1:
            length = struct.unpack_from(">H", data, offset)[0]
            offset += 2
            raw = data[offset : offset + length]
            offset += length
            text = raw.decode("utf-8")
            replacement = replacements.get(text)
            if replacement is None:
                output.extend(struct.pack(">H", length))
                output.extend(raw)
            else:
                encoded = replacement.encode("utf-8")
                output.extend(struct.pack(">H", len(encoded)))
                output.extend(encoded)
                changed.add(text)
        elif tag in {3, 4}:
            output.extend(data[offset : offset + 4])
            offset += 4
        elif tag in {5, 6}:
            output.extend(data[offset : offset + 8])
            offset += 8
            index += 1
        elif tag in {7, 8, 16, 19, 20}:
            output.extend(data[offset : offset + 2])
            offset += 2
        elif tag in {9, 10, 11, 12, 17, 18}:
            output.extend(data[offset : offset + 4])
            offset += 4
        elif tag == 15:
            output.extend(data[offset : offset + 3])
            offset += 3
        else:
            raise ValueError(f"Tag desconhecida {tag} no constant pool de {name}")

        index += 1

    missing = set(replacements) - changed
    if missing:
        raise ValueError(f"Constantes não encontradas em {name}: {sorted(missing)!r}")

    output.extend(data[offset:])
    return bytes(output), len(changed)


def main() -> None:
    if not SOURCE_JAR.is_file():
        raise FileNotFoundError(f"JAR original não encontrado: {SOURCE_JAR}")

    total = 0
    with zipfile.ZipFile(SOURCE_JAR) as jar:
        for entry, replacements in REPLACEMENTS.items():
            patched, count = patch_class(jar.read(entry), replacements, entry)
            destination = OVERLAY / entry
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(patched)
            print(f"{entry}: {count} constantes traduzidas")
            total += count

    print(f"Constantes alteradas: {total}")


if __name__ == "__main__":
    main()
