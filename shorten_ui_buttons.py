#!/usr/bin/env python3
"""Encurta rótulos de botões pt-BR para evitar estouro nos layouts."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "overlay"

UI_LABELS = {
    "Comece a preparar": "Preparar",
    "MELHORIAS DA CONSTRUÇÃO": "MELHORIAS",
    "Saco de troca": "Trocar saco",
    "Armazene itens correspondentes": "Guardar iguais",
    "De volta à mochila": "Voltar",
    "Mochila de artesanato": "Criar mochila",
    "Actualização da Compra": "Comprar melhoria",
    "Adicionar ao pátio": "Adicionar",
    "Actualizar os projectos": "Atualizar",
    "Produzir neste banco": "Produzir",
    "Detalhes da estação": "Ver estação",
    "Pausar o cuidado": "Pausar",
    "Treinar +1 de Maestria": "Treinar +1",
    "Voltar ao Diário": "Voltar",
    "Direcção e comprimento": "Definir trajeto",
    "Reveja o terreno": "Revisar",
    "Estação de atualização": "Melhorias",
    "Escolher novo início": "Novo início",
    "Iniciar túnel revisado": "Iniciar túnel",
    "Pausar o túnel salvo": "Pausar túnel",
    "Configurações do local de trabalho": "Configurar",
    "Atualizações da estação": "Melhorias",
    "Amarre esta árvore": "Vincular",
    "Abençoe com 5 Essência de Vida": "Abençoar",
    "Desenraiza esta árvore": "Desenraizar",
    "Mostrar o espaço em crescimento": "Ver área",
    "Recolha de fibras": "Coletar fibras",
    "Registos de reserva de caracteres": "Reservar troncos",
    "Atribuir serviço de guarda": "Designar guarda",
    "Regressar à vida civil": "Dispensar guarda",
    "Kit de devoluções": "Devolver kit",
    "Convidar para a Estalagem": "Convidar",
    "Cancelar o convite": "Cancelar",
    "Andar para baixo": "Descer",
    "3 mais curto": "Encurtar 3",
    "Túnel de nível": "Túnel reto",
    "Escadas para cima": "Escada acima",
    "Escadas para baixo": "Escada abaixo",
    "Quarto 9 x 9 x 5": "Sala 9×9×5",
    "Adicionar túnel revisado": "Adicionar túnel",
    "Pausar o túnel": "Pausar",
    "Configuração da base": "Configurar base",
    "Armazenamento de saída aberto": "Abrir depósito",
    "Escavar em direção ao Norte": "Escavar norte",
    "Salvar e revisar": "Salvar",
    "Compre outro cavalo.": "Comprar cavalo",
    "Vai para o quarto.": "Abrir sala",
    "Leva-me lá.": "Ir agora",
    "Reciclar um para obter materiais": "Reciclar",
    "Mostrar Tobin os adereços que carrega": "Mostrar itens",
    "Mostre-me o que está fazendo.": "Mostrar itens",
    "Escolha células nesta mina": "Selecionar células",
    "Eliminar a selecção": "Limpar seleção",
    "Catálogo de construção": "Catálogo",
    "Mostrar no mundo": "Visualizar",
    "Aplicar a disposição do nó": "Aplicar",
    "Gerenciar o pessoal da loja": "Funcionários",
    "Reveja o rebanho": "Ver rebanho",
    "Rever camas de colheita": "Ver plantio",
    "Cuidar do bosque": "Ver bosque",
    "De volta ao celeiro": "Voltar",
    "Os meus animais.": "Meus animais",
    "Caixa de alimentos": "Alimentos",
    "Iniciar o trabalho no bosque": "Iniciar trabalho",
    "Enviar aos administradores": "Enviar",
    "Voltar à folha de caracteres": "Voltar",
    "De volta ao planejador de minas": "Voltar",
    "Expandir o armazenamento": "Expandir",
    "Teletransporte para mim": "Teletransportar",
    "Gerenciar galerias de mina": "Gerir minas",
    "Navegar por todas as culturas": "Ver cultivos",
    "Navegar em todas as receitas": "Ver receitas",
    "Navegar por todos os planos": "Ver projetos",
    "Quantidade de artesanato": "Quantidade",
    "Tarefas para o local de trabalho salvo": "Tarefas",
    "Remover o local de trabalho": "Remover",
    "Salvar local de trabalho": "Salvar",
    "De volta ao trabalho": "Voltar",
    "Locais de trabalho": "Locais",
    "Criar local de trabalho": "Criar local",
    "Gerenciar local de trabalho": "Gerenciar",
    "Redimensionar o local de trabalho": "Redimensionar",
    "Gerenciar galerias de mina": "Gerir minas",
    "Serviço de guarda": "Guarda",
    "CONSTRUÇÃO DE PRODUTOS": "PRODUÇÃO",
    "Visualização de lista": "Ver lista",
    "Sacos de recursos vazios": "Sacos vazios",
}

LANG_LABELS = {
    "aetherhaven_difficulty.lang": {
        "aetherhaven.difficulty.back": "Resetar",
        "aetherhaven.difficulty.journalServerButton": "Dificuldade",
    },
    "aetherhaven_ui_journal_items_tail.lang": {
        "aetherhaven.ui.journalSettings.personalSaveButton": "Salvar",
        "aetherhaven.ui.journalSettings.personalResetButton": "Resetar",
        "aetherhaven.ui.journalSettings.resetDefaultsButton": "Resetar",
        "aetherhaven.ui.townJournal.guide.giftToggleShow": "Ver presentes",
        "aetherhaven.ui.townJournal.guide.giftToggleHide": "Ocultar presentes",
        "aetherhaven.ui.townJournal.guide.scheduleToggleShow": "Ver rotina",
        "aetherhaven.ui.townJournal.guide.scheduleToggleHide": "Ocultar rotina",
        "aetherhaven.ui.townJournal.abandon": "Abandonar",
        "aetherhaven.ui.townJournal.abandonConfirm": "Sim, abandonar",
        "aetherhaven.ui.townJournal.abandonCancel": "Cancelar",
        "aetherhaven.ui.townJournal.plotRemoveConfirm": "Sim, remover",
        "aetherhaven.ui.journalSettings.speech.enable": "Ativar vozes",
    },
    "aetherhaven_ui_quest_board.lang": {
        "aetherhaven.ui.questBoard.abandonButton": "Abandonar",
    },
    "aetherhaven_ui_town.lang": {
        "aetherhaven.ui.chartertown.dissolve": "Dissolver",
        "aetherhaven.ui.plotconstruction.decorationBuild": "Como decoração",
    },
    "aetherhaven_wall_placement.lang": {
        "aetherhaven.ui.wallplacement.styleNext": "Próximo estilo",
        "aetherhaven.ui.wallplacement.stylePrev": "Estilo anterior",
    },
    "aetherhaven_fields.lang": {
        "ui.copy": "Copiar plano",
        "ui.unlocks.back": "Voltar",
    },
    "aetherhaven_garden.lang": {
        "ui.uprootConfirm": "Confirmar",
    },
    "aetherhaven_plot_move.lang": {
        "aetherhaven.ui.plotplacement.cancel": "Cancelar",
    },
    "aetherhaven_feasts_production.lang": {
        "aetherhaven.ui.feast.confirm": "Iniciar banquete",
    },
}


def update_ui_files() -> tuple[int, int]:
    files_changed = 0
    replacements = 0
    pattern = re.compile(r'(\bText:\s*")([^"]+)(")')
    for path in ROOT.rglob("*.ui"):
        text = path.read_text(encoding="utf-8-sig")
        lines = text.splitlines(keepends=True)
        output: list[str] = []
        index = 0
        while index < len(lines):
            line = lines[index]
            # Só altera propriedades Text dentro de componentes acionáveis.
            # Isso evita encurtar títulos e explicações que reutilizem a mesma frase.
            if not re.search(r'\b(?:TextButton|Button)\b[^;{]*\{', line):
                output.append(line)
                index += 1
                continue

            block: list[str] = []
            depth = 0
            while index < len(lines):
                current = lines[index]
                block.append(current)
                depth += current.count("{") - current.count("}")
                index += 1
                if depth <= 0:
                    break

            block_text = "".join(block)

            def repl(match: re.Match[str]) -> str:
                nonlocal replacements
                value = match.group(2).strip()
                if value not in UI_LABELS:
                    return match.group(0)
                leading = match.group(2)[: len(match.group(2)) - len(match.group(2).lstrip())]
                trailing = match.group(2)[len(match.group(2).rstrip()) :]
                replacements += 1
                return f"{match.group(1)}{leading}{UI_LABELS[value]}{trailing}{match.group(3)}"

            output.append(pattern.sub(repl, block_text))

        updated = "".join(output)
        if updated != text:
            path.write_text(updated, encoding="utf-8", newline="\n")
            files_changed += 1
    return files_changed, replacements


def update_lang_files() -> tuple[int, int]:
    base = ROOT / "Server" / "Languages" / "pt-BR"
    files_changed = 0
    replacements = 0
    for filename, entries in LANG_LABELS.items():
        path = base / filename
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        output: list[str] = []
        changed = False
        for line in lines:
            if "=" not in line or line.lstrip().startswith(("#", "!")):
                output.append(line)
                continue
            key, _value = line.split("=", 1)
            lookup = key.strip()
            if lookup in entries:
                spacing = " " if key.endswith(" ") else ""
                output.append(f"{key}={spacing}{entries[lookup]}")
                replacements += 1
                changed = True
            else:
                output.append(line)
        if changed:
            path.write_text("\n".join(output) + "\n", encoding="utf-8", newline="\n")
            files_changed += 1
    return files_changed, replacements


if __name__ == "__main__":
    ui_files, ui_count = update_ui_files()
    lang_files, lang_count = update_lang_files()
    print(f"UI: {ui_count} rótulos em {ui_files} arquivos")
    print(f"LANG: {lang_count} rótulos em {lang_files} arquivos")
