#!/usr/bin/env python3
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parent
PT = ROOT / "overlay" / "Server" / "Languages" / "pt-BR"
LINE = re.compile(r"^\s*([^#!\s][^=]*?)\s*=\s*(.*)$")

TRANSLATIONS = {
    "aetherhaven_community.lang": {
        "building.name": "Centro Comunitário",
    },
    "aetherhaven_critters.lang": {
        "museum.wing.name": "Viveiro",
        "museum.wing.description": "Pequenas criaturas capturadas com a Rede de Criaturas.",
    },
    "aetherhaven_garden.lang": {
        "ui.title": "JARDIM ESPIRITUAL",
        "ui.summary": "VASOS {used} / {allowed}",
        "ui.mastery": "MAESTRIA DE ROWAN {level}",
        "ui.upgrades": "Melhorias do jardim",
        "ui.refresh": "Atualizar",
        "ui.stores": "ESTOQUE DO JARDIM DE INVERNO",
        "ui.stores.empty": "Ainda não há nada armazenado. Plantas e pétalas chegarão aqui quando Rowan trouxer cada colheita.",
        "ui.collect": "Coletar tudo",
        "ui.stock.tip": "{name}. {count} de {max} armazenados. Selecione para retirar.",
        "hint.permission": "Você precisa de permissão para administrar os edifícios desta cidade e modificar o jardim.",
        "message.outside": "Um Vaso Espiritual só desperta dentro dos limites da sua cidade.",
    },
    "aetherhaven_housing.lang": {
        "offer": "Vamos encontrar uma casa para você.",
        "accept": "Vou preparar uma casa para você.",
        "later": "Outra hora.",
        "finish": "Sua casa está pronta.",
        "back": "Voltar.",
    },
    "aetherhaven_landmarks.lang": {
        "cmd.off": "Os pontos de referência estão desativados neste servidor.",
        "cmd.notFound": "Nenhum ponto de referência possui um ID começando com {id}.",
        "cmd.ambiguous": "Mais de um ponto de referência possui um ID começando com {id}. Informe mais caracteres.",
        "cmd.nothingHere": "Você não está dentro de um ponto de referência, e não há nenhum em um raio de {radius} blocos.",
    },
    "aetherhaven_lockpick.lang": {
        "shop.title": "Lock Picks",
    },
    "aetherhaven_mail.lang": {
        "page.title": "Caixa de Correio",
    },
    "aetherhaven_noticeboard.lang": {
        "noTown": "Este quadro de avisos ainda não está dentro de uma cidade. Primeiro, entre em uma cidade ou funde uma.",
        "page.title": "QUADRO DE AVISOS DA CIDADE",
    },
    "aetherhaven_outposts.lang": {
        "cmd.desc": "Administração: visualizar e testar os postos avançados deste mundo",
        "page.title": "ESTANDARTE DA CIDADE",
    },
    "aetherhaven_population.lang": {
        "summary": "Nível da cidade: {level}   |   Moradores: {residents} / {capacity}   |   Comida: {food}",
    },
    "aetherhaven_projects.lang": {
        "page.title": "PROJETOS DA CIDADE",
        "page.summary": "CONCLUÍDOS {done} / {total}",
    },
    "aetherhaven_shops.lang": {
        "sign.hint": "Pressione [{key}] para ler a Placa de Aluguel",
        "page.title": "PLACA DE ALUGUEL",
        "page.state.private": "Este edifício ainda não foi oferecido a ninguém.",
        "page.offer.private": "Não oferecido",
        "page.offer.rent": "Para alugar",
        "page.priceStep": "Ajustes de 5 moedas de ouro",
        "page.save": "Salvar oferta",
        "page.giveBack": "Devolver o edifício",
        "page.note.unsaved": "Ainda não foi salvo.",
        "page.note.savedPrivate": "Salvo. O edifício não está sendo oferecido.",
        "page.note.rented": "Você alugou este edifício.",
    },
    "aetherhaven_support.lang": {
        "commands.aetherhaven.support.desc": "Enviar dados de salvamento do mod para a equipe do Aetherhaven prestar suporte de depuração",
        "commands.aetherhaven.support.upload.desc": "Enviar salvamentos de cidades, registros de auditoria dos moradores e logs recentes do servidor",
    },
    "aetherhaven_townsfolk_profile.lang": {
        "maximum": "Máximo",
    },
    "aetherhaven_trophies.lang": {
        "museum.wing.name": "Troféus de Festivais",
        "museum.wing.description": "Uma lembrança de cada festival do ano, conquistada ao participar com a sua cidade.",
    },
    "server.lang": {
        "memories.categories.Aetherhaven.title": "Moradores",
    },
}


def parse(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in text.splitlines():
        match = LINE.match(raw)
        if match:
            out[match.group(1).strip()] = match.group(2).strip()
    return out


changed = 0
for filename, entries in TRANSLATIONS.items():
    target = PT / filename
    existing_text = target.read_text(encoding="utf-8-sig") if target.exists() else ""
    existing = parse(existing_text)
    additions = [f"{key}={value}" for key, value in entries.items() if key not in existing]
    if additions:
        separator = "" if not existing_text else ("" if existing_text.endswith("\n") else "\n") + "\n# Chaves finais revisadas manualmente\n"
        target.write_text(existing_text + separator + "\n".join(additions) + "\n", encoding="utf-8")
        changed += len(additions)
    print(f"{filename}: {len(additions)} linhas adicionadas")

if changed != 49:
    raise SystemExit(f"Esperava adicionar 49 chaves, mas foram adicionadas {changed}.")
print(f"Total: {changed} chaves adicionadas")
