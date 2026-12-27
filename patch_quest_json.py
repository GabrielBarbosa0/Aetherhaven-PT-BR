#!/usr/bin/env python3
"""Localiza os textos de fallback dos JSONs de missao do pacote Quests.

O HUD nem sempre respeita as chaves ``*LangKey``. Para impedir que o texto em
ingles apareca nesses caminhos, esta ferramenta copia os JSONs para o overlay e
substitui titulo, descricao e objetivos pelas traducoes pt-BR correspondentes.
"""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path


QUEST_PREFIX = "subplugin-packs/Quests/Server/Aetherhaven/Quests/"
LANG_PREFIX = "Server/Languages/"
LINE_RE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")


MANUAL = {
    "q_bard": {
        "title": "Uma canção para nossa cidade",
        "description": "Convide Elias para fazer do salão da guilda seu palco habitual.",
        "objective.stage": "Disponibilize um salão da guilda concluído para Elias se apresentar.",
        "objective.talk": "Dê as boas-vindas a Elias na cidade.",
    },
    "q_build_inn": {
        "objective.talk": "Avise o estalajadeiro que a estalagem está concluída.",
    },
    "q_crafter": {
        "title": "Espaço para criar",
        "description": "Construa uma oficina para Tobin ensinar trabalhos artesanais aos moradores.",
        "objective.token": "Pegue com Tobin a ficha de terreno da oficina de artesão.",
        "objective.build": "Construa a oficina de artesão.",
        "objective.talk": "Volte até Tobin.",
    },
    "q_curator": {
        "description": "Construa um museu para o Professor Quillfeather abrigar as descobertas da cidade.",
        "objective.token": "Pegue com o Professor Quillfeather a ficha de terreno do museu.",
        "objective.build": "Construa o museu.",
        "objective.talk": "Volte até o Professor Quillfeather.",
    },
    "q_doctor": {
        "title": "Um lugar para se recuperar",
        "description": "Construa uma clínica para Elara cuidar dos moradores e guardas feridos.",
        "objective.token": "Pegue com Elara a ficha de terreno da clínica.",
        "objective.build": "Construa a clínica.",
        "objective.talk": "Volte até Elara.",
    },
    "q_druid": {
        "description": "Construa um conservatório para Rowan cultivar plantas para a alquimia.",
        "objective.token": "Pegue com Rowan a ficha de terreno do conservatório.",
        "objective.build": "Construa o conservatório.",
        "objective.talk": "Volte até Rowan.",
    },
    "q_farming_workplace": {
        "title": "Trigo para a cidade",
        "description": (
            "Irienne ensinará você a criar um local de trabalho agrícola. Os moradores "
            "plantam e cuidam do próprio trigo para sustentar mais residentes. Esse local "
            "de trabalho gera abastecimento de comida, não itens para coletar."
        ),
        "objective.unlock": (
            "Desbloqueie locais de trabalho agrícolas nas melhorias de edifício e de "
            "locais de trabalho de Irienne."
        ),
        "objective.choose": (
            "Marque um terreno livre com o Cajado de Construção, escolha Agricultura e "
            "salve. Inclua pelo menos quatro espaços livres de terra, grama ou solo arado."
        ),
        "objective.bench": (
            "Coloque uma Bancada do Fazendeiro dentro da área marcada, no mesmo nível dos "
            "espaços de cultivo."
        ),
        "objective.tend": (
            "Empregue um residente, habilite Agricultura nas prioridades de trabalho e "
            "deixe que ele plante trigo e conclua os cuidados. Não são necessárias sementes. "
            "Cada plantação comestível cuidada na área adiciona 1 ponto de alimento; 2 pontos "
            "sustentam 1 residente. Os trabalhadores continuarão plantando nos espaços de "
            "solo livres restantes. Nenhum item é produzido no inventário."
        ),
        "objective.talk": (
            "Volte até Irienne para conversar sobre o abastecimento de comida da cidade."
        ),
    },
    "q_first_workplace": {
        "objective.unlock": "Desbloqueie um tipo de local de trabalho nas melhorias de edifício e de locais de trabalho de um morador.",
        "objective.choose": "Escolha o tipo na página do local de trabalho e salve.",
    },
    "q_halloween_shelter": {
        "description": "Construa uma Casa Assombrada para que Jack Hollow possa se estabelecer na cidade.",
        "objective.build": "Construa a Casa Assombrada.",
        "objective.talk": "Fale com Jack.",
    },
    "q_leatherworker": {
        "title": "Couros e trabalhos manuais",
        "description": "Construa um curtume para Hazel preparar peles e artigos de couro.",
        "objective.token": "Pegue com Hazel a ficha de terreno do curtume.",
        "objective.build": "Construa o curtume.",
        "objective.talk": "Volte até Hazel.",
    },
    "q_monster_hunter": {
        "title": "Através da brecha",
        "description": "Construa para Kael uma cabana com uma arena para caçadas de sobrevivência.",
        "objective.token": "Pegue com Kael a ficha de terreno da cabana do caçador.",
        "objective.build": "Construa a cabana do caçador.",
        "objective.talk": "Volte até Kael.",
    },
    "q_stablemaster": {
        "title": "Espaço para correr",
        "description": "Construa para Wren Hartwell um estábulo com piquete.",
        "objective.token": "Pegue com Wren a ficha de terreno do estábulo.",
        "objective.build": "Construa o estábulo.",
        "objective.talk": "Volte até Wren.",
    },
    "q_warehouse": {
        "title": "Um lugar para cada coisa",
        "description": "Construa um armazém para Mara organizar os estoques da cidade e empregar entregadores.",
        "objective.token": "Pegue com Mara a ficha de terreno do armazém.",
        "objective.build": "Construa o armazém.",
        "objective.talk": "Volte até Mara.",
    },
}


def parse_lang(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in text.splitlines():
        match = LINE_RE.match(line)
        if match:
            entries[match.group(1).strip()] = match.group(2)
    return entries


def load_languages(
    archive: zipfile.ZipFile, overlay: Path, locale: str
) -> dict[str, dict[str, str]]:
    bundles: dict[str, dict[str, str]] = {}
    prefix = f"{LANG_PREFIX}{locale}/"
    for name in archive.namelist():
        if name.startswith(prefix) and name.endswith(".lang"):
            bundles[Path(name).stem] = parse_lang(
                archive.read(name).decode("utf-8-sig")
            )

    local_dir = overlay / "Server" / "Languages" / locale
    if local_dir.exists():
        for path in local_dir.glob("*.lang"):
            bundles[path.stem] = parse_lang(path.read_text(encoding="utf-8-sig"))
    return bundles


def lookup(bundles: dict[str, dict[str, str]], lang_key: str | None) -> str | None:
    if not lang_key or "." not in lang_key:
        return None
    bundle, key = lang_key.split(".", 1)
    return bundles.get(bundle, {}).get(key)


def build_translation_memory(
    english: dict[str, dict[str, str]], portuguese: dict[str, dict[str, str]]
) -> dict[str, str]:
    candidates: dict[str, set[str]] = {}
    for bundle, en_entries in english.items():
        pt_entries = portuguese.get(bundle, {})
        for key, source in en_entries.items():
            translated = pt_entries.get(key)
            if translated and translated != source:
                candidates.setdefault(source, set()).add(translated)
    return {
        source: next(iter(values))
        for source, values in candidates.items()
        if len(values) == 1
    }


def translated_value(
    current: str | None,
    lang_key: str | None,
    portuguese: dict[str, dict[str, str]],
    memory: dict[str, str],
) -> str | None:
    return lookup(portuguese, lang_key) or (memory.get(current) if current else None)


def patch_quest(
    quest: dict,
    portuguese: dict[str, dict[str, str]],
    memory: dict[str, str],
) -> int:
    changed = 0
    quest_id = quest.get("id", "")
    manual = MANUAL.get(quest_id, {})

    for field in ("title", "description"):
        replacement = manual.get(field) or translated_value(
            quest.get(field), quest.get(f"{field}LangKey"), portuguese, memory
        )
        if replacement and replacement != quest.get(field):
            quest[field] = replacement
            changed += 1

    for objective in quest.get("objectives", []):
        objective_id = objective.get("id", "")
        for field in ("text", "hudText"):
            replacement = manual.get(f"objective.{objective_id}") if field == "text" else None
            replacement = replacement or translated_value(
                objective.get(field),
                objective.get(f"{field}LangKey"),
                portuguese,
                memory,
            )
            if replacement and replacement != objective.get(field):
                objective[field] = replacement
                changed += 1
    return changed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--overlay", type=Path, default=Path("overlay"))
    args = parser.parse_args()

    files = 0
    fields = 0
    unresolved: list[str] = []
    with zipfile.ZipFile(args.jar) as archive:
        english = load_languages(archive, args.overlay, "en-US")
        portuguese = load_languages(archive, args.overlay, "pt-BR")
        memory = build_translation_memory(english, portuguese)

        for name in archive.namelist():
            if not (name.startswith(QUEST_PREFIX) and name.endswith(".json")):
                continue
            quest = json.loads(archive.read(name))
            changed = patch_quest(quest, portuguese, memory)
            if changed:
                target = args.overlay / Path(name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    json.dumps(quest, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
                files += 1
                fields += changed

            for field in ("title", "description"):
                value = quest.get(field, "")
                if re.search(r"\b(the|to|and|build|town|place|work|your)\b", value, re.I):
                    unresolved.append(f"{quest.get('id')}.{field}={value}")
            for objective in quest.get("objectives", []):
                value = objective.get("text", "")
                if re.search(r"\b(the|to|and|build|town|place|work|your)\b", value, re.I):
                    unresolved.append(
                        f"{quest.get('id')}.objective.{objective.get('id')}={value}"
                    )

    print(f"JSONs de missão gravados: {files}; campos localizados: {fields}")
    if unresolved:
        print("Possíveis textos em inglês restantes:")
        for item in unresolved:
            print(f"  {item}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
