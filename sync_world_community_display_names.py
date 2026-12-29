#!/usr/bin/env python3
"""Normalize imported Aetherhaven community-building names in a world save."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


NAMES = {
    "plot_community_0860c172_angel_statue.json": "Estátua de Anjo",
    "plot_community_0860c172_armory.json": "Arsenal",
    "plot_community_0860c172_better_warehouse.json": "Armazém Melhorado",
    "plot_community_0860c172_big_artisan_workshop.json": "Grande Oficina de Artesão",
    "plot_community_0860c172_big_blacksmith.json": "Grande Ferraria",
    "plot_community_0860c172_big_house.json": "Casa Grande",
    "plot_community_0860c172_big_house_1.json": "Casa Grande 1",
    "plot_community_0860c172_big_house_2.json": "Casa Grande 2",
    "plot_community_0860c172_big_house_3.json": "Casa Grande 3",
    "plot_community_0860c172_big_house_4.json": "Casa Grande 4",
    "plot_community_0860c172_big_house_5.json": "Casa Grande 5",
    "plot_community_0860c172_big_inn.json": "Estalagem Grande",
    "plot_community_0860c172_big_miner.json": "Mina Grande",
    "plot_community_0860c172_big_player_shop.json": "Loja Grande do Jogador",
    "plot_community_0860c172_bridg.json": "Ponte",
    "plot_community_0860c172_bridge_house.json": "Casa da Ponte",
    "plot_community_0860c172_broken_bridge.json": "Ponte Quebrada",
    "plot_community_0860c172_builder_house.json": "Casa do Construtor",
    "plot_community_0860c172_castle_house.json": "Casa do Castelo",
    "plot_community_0860c172_cliniic.json": "Clínica",
    "plot_community_0860c172_conserv.json": "Conservatório",
    "plot_community_0860c172_courier.json": "Correio",
    "plot_community_0860c172_crane.json": "Guindaste",
    "plot_community_0860c172_crystal_shop.json": "Loja de Cristais",
    "plot_community_0860c172_fallen_tree_bridge.json": "Ponte de Árvore Caída",
    "plot_community_0860c172_female_statue.json": "Estátua Feminina",
    "plot_community_0860c172_festival_square_with_fountain.json": "Praça do Festival com Fonte",
    "plot_community_0860c172_fish_statue.json": "Estátua de Peixe",
    "plot_community_0860c172_fishshop.json": "Peixaria",
    "plot_community_0860c172_gaia_altar_big.json": "Grande Altar de Gaia",
    "plot_community_0860c172_horse_stable1.json": "Estábulo de Cavalos 1",
    "plot_community_0860c172_horse_stable2.json": "Estábulo de Cavalos 2",
    "plot_community_0860c172_hunter_base.json": "Salão da Guilda",
    "plot_community_0860c172_jfisherman.json": "DECORAÇÃO | Cabana de Pescador",
    "plot_community_0860c172_jsawmill.json": "Serraria",
    "plot_community_0860c172_jtourist_portal.json": "Portal Turístico",
    "plot_community_0860c172_lab.json": "Laboratório",
    "plot_community_0860c172_leatherworkshop.json": "Oficina de Couro",
    "plot_community_0860c172_medieval_barn.json": "Celeiro e Fazenda da Vila",
    "plot_community_0860c172_medieval_big_windmill.json": "Grande Moinho Medieval",
    "plot_community_0860c172_medieval_town_hall.json": "Prefeitura Medieval",
    "plot_community_0860c172_merch_market.json": "Mercado de Mercadores",
    "plot_community_0860c172_park_with_pond.json": "Parque com Lago",
    "plot_community_0860c172_restaurant_with_a_garden.json": "Restaurante com Jardim",
    "plot_community_0860c172_small_flower_shop.json": "Pequena Floricultura",
    "plot_community_0860c172_small_furniture_shop.json": "Pequena Loja de Móveis",
    "plot_community_0860c172_small_pond.json": "Pequeno Lago",
    "plot_community_0860c172_small_pyro_shop.json": "Pequena Loja de Fogos",
    "plot_community_0860c172_stonehenge_big.json": "Grande Stonehenge",
    "plot_community_0860c172_temple.json": "Templo",
    "plot_community_0860c172_warehouse.json": "Armazém",
    "plot_community_0860c172_water_tower.json": "Torre de Água",
    "plot_community_0860c172_well.json": "Poço",
}

DISPLAY_NAME = re.compile(r'("displayName"\s*:\s*)"(?:[^"\\]|\\.)*"')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("buildings_dir", type=Path)
    args = parser.parse_args()

    changed = 0
    missing = []
    for filename, translated in NAMES.items():
        path = args.buildings_dir / filename
        if not path.exists():
            missing.append(filename)
            continue
        raw = path.read_text(encoding="utf-8", errors="replace")
        replacement = json.dumps(translated, ensure_ascii=False)
        updated, count = DISPLAY_NAME.subn(r"\1" + replacement, raw, count=1)
        if count != 1:
            raise RuntimeError(f"displayName não encontrado em {path}")
        if updated != raw:
            path.write_text(updated, encoding="utf-8")
            changed += 1

    print(f"Nomes atualizados: {changed}")
    print(f"Arquivos ausentes: {len(missing)}")
    for filename in missing:
        print(filename)


if __name__ == "__main__":
    main()
