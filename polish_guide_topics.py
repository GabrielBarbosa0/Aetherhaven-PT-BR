#!/usr/bin/env python3
"""Revisão terminológica posterior à tradução automática do guia."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path


NAMES = {
    "mechanics.md": "Mecânicas",
    "villagers.md": "Aldeões",
    "curiosities.md": "Curiosidades",
    "mechanic_apprentice_workplaces.md": "Locais de trabalho de aprendizes",
    "mechanic_floating_gifts.md": "Presentes flutuantes",
    "mechanic_guild_hall_and_guards.md": "Sede da Guilda e guardas",
    "mechanic_hunting.md": "Cabana do Caçador e arena",
    "mechanic_inn_pool_visitors.md": "Estalagem e visitantes",
    "mechanic_jewelry.md": "Joias",
    "mechanic_path_designer_shovel.md": "Pá de criação de caminhos",
    "mechanic_plot_creator_staff.md": "Bastão de criação de lotes",
    "mechanic_plot_placement_staff.md": "Bastão de posicionamento de lotes",
    "mechanic_plot_tokens.md": "Fichas de terreno",
    "mechanic_townsfolk_stats.md": "Atributos e equipamentos dos moradores",
    "mechanic_town_records_shelf.md": "Estante de Registros da Cidade",
    "mechanic_villager_needs.md": "Necessidades dos aldeões",
    "curiosity_archaeology.md": "Locais de escavação e relíquias",
    "curiosity_lockpicking.md": "Cofres e Lock Pick",
    "workplace_alchemy.md": "Local de trabalho de Alquimia",
    "workplace_armorCrafting.md": "Local de trabalho de Criação de Armaduras",
    "workplace_berries.md": "Pomar de Frutas Vermelhas",
    "workplace_blacksmithing.md": "Local de trabalho de Ferraria",
    "workplace_blockWorkshop.md": "Oficina de Blocos",
    "workplace_building.md": "Pátio do Construtor",
    "workplace_commerce.md": "Comércio e atendentes de loja",
    "workplace_cooking.md": "Local de trabalho de Culinária",
    "workplace_crafting.md": "Local de trabalho de Artesanato",
    "workplace_farming.md": "Local de trabalho de Agricultura",
    "workplace_jewelry.md": "Local de trabalho de Joalheria",
    "workplace_leatherworking.md": "Local de trabalho de Curtume",
    "workplace_logistics.md": "Logística e entregas",
    "workplace_mining.md": "Local de trabalho de Mineração",
    "workplace_mycology.md": "Local de trabalho de Micologia",
    "workplace_ranching.md": "Local de trabalho de Pecuária",
    "workplace_salvaging.md": "Local de trabalho de Reciclagem",
    "workplace_smelting.md": "Local de trabalho de Fundição",
}

REPLACEMENTS = {
    "O Estalagem": "A Estalagem",
    "o Estalagem": "a Estalagem",
    "no Estalagem": "na Estalagem",
    "do Estalagem": "da Estalagem",
    "ao Estalagem": "à Estalagem",
    "Piscina da pousada": "Estalagem",
    "piscina da pousada": "estalagem",
    "Salão da guilda": "Sede da Guilda",
    "salão da guilda": "Sede da Guilda",
    "guild hall": "Sede da Guilda",
    "Agricultura local de trabalho": "local de trabalho de Agricultura",
    "Farming local de trabalho": "local de trabalho de Agricultura",
    "Ranching local de trabalho": "local de trabalho de Pecuária",
    "Pecuária local de trabalho": "local de trabalho de Pecuária",
    "Cozinhando local de trabalho": "local de trabalho de Culinária",
    "Micologista local de trabalho": "local de trabalho de Micologia",
    "Mineração local de trabalho": "local de trabalho de Mineração",
    "Ferraria local de trabalho": "local de trabalho de Ferraria",
    "Fundição local de trabalho": "local de trabalho de Fundição",
    "Moradores local de trabalho": "local de trabalho dos moradores",
    "Moradores locais de trabalho": "locais de trabalho dos moradores",
    "Aprendiz locais de trabalho": "locais de trabalho de aprendizes",
    "Berry Patch": "Pomar de Frutas Vermelhas",
    "Town Journal": "Jornal da Cidade",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args()

    with zipfile.ZipFile(args.jar) as archive:
        npc_names: dict[str, str] = {}
        prefix = "Server/Aetherhaven/GuideTopics/en-US/"
        for entry in archive.namelist():
            filename = entry.removeprefix(prefix)
            if not entry.startswith(prefix) or not filename.startswith("villager_") or not filename.endswith(".md"):
                continue
            text = archive.read(entry).decode("utf-8-sig")
            match = re.search(r"(?m)^name:\s*[\"']?(.*?)[\"']?\s*$", text)
            if match:
                npc_names[filename] = match.group(1).strip().strip('"\'')

    changed = 0
    for path in sorted(args.dir.glob("*.md")):
        text = path.read_text(encoding="utf-8-sig")
        wanted_name = npc_names.get(path.name, NAMES.get(path.name))
        if wanted_name:
            text = re.sub(r"(?m)^name:.*$", f"name: {wanted_name}", text, count=1)
        for source, target in REPLACEMENTS.items():
            text = text.replace(source, target)
        path.write_text(text, encoding="utf-8", newline="\n")
        changed += 1

    print(f"Páginas revisadas: {changed}")
    print(f"Nomes próprios de NPC restaurados: {len(npc_names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
