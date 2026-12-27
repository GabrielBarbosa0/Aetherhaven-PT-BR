#!/usr/bin/env python3
"""Corrige textos residuais e traducoes literais ruins nos arquivos .ui."""

from pathlib import Path


ROOT = Path(__file__).parent / "overlay" / "Common" / "UI" / "Custom" / "Aetherhaven"

# A substituicao inclui as aspas para nao alterar identificadores internos.
REPLACEMENTS = {
    # Residuos em ingles
    "ADOPT": "ADOTAR",
    "ARCHER": "ARQUEIRO",
    "ATTRIBUTES": "ATRIBUTOS",
    "BOTTLE": "FRASCO",
    "BREW": "PREPARAR",
    "BREWING": "PREPARANDO",
    "COLD": "FRIO",
    "COOLER": "MAIS FRIO",
    "FIRST": "PRIMEIRO",
    "FLASK UPGRADES": "MELHORIAS DO FRASCO",
    "GOOD": "BOM",
    "GREAT": "ÓTIMO",
    "HOT": "QUENTE",
    "HOTTER": "MAIS QUENTE",
    "INGREDIENTS": "INGREDIENTES",
    "KNIGHT": "CAVALEIRO",
    "LABORATORY": "LABORATÓRIO",
    "LAST": "ÚLTIMO",
    "LOCKED": "BLOQUEADO",
    "MASTERY": "MAESTRIA",
    "OFF": "DESLIGADO",
    "OUT": "SAÍDA",
    "PATTERNS": "MOLDES",
    "PERFECT": "PERFEITO",
    "QUALITY": "QUALIDADE",
    "RECIPES": "RECEITAS",
    "REFRESH": "ATUALIZAR",
    "REWARD": "RECOMPENSA",
    "SET": "DEFINIR",
    "TUNNEL LENGTH": "COMPRIMENTO DO TÚNEL",
    "UNLOCK": "DESBLOQUEAR",
    "WAS": "ERA",
    "YOU": "VOCÊ",
    "Flask 1 de 1": "Frasco 1 de 1",
    "Mineshaft name": "Nome da mina",
    "MINESHAFT": "MINA",
    "Search": "Buscar",
    "Search by name": "Buscar por nome",
    "Search items...": "Buscar itens...",
    "Search recipes": "Buscar receitas",
    "Unpin": "Desafixar",
    "Workplace name": "Nome do local de trabalho",
    "Your townsfolk's name": "Nome do seu morador",
    "Stoke": "Avivar",

    # Misturas de ingles e portugues
    "ANIMAIS BARN": "ANIMAIS DO CELEIRO",
    "Comboio +1 Mastery": "Treinar +1 de Maestria",
    "Craft neste banco": "Produzir neste banco",
    "INN GUEST LIVRE": "VAGA PARA HÓSPEDE DA ESTALAGEM",
    "LODGE DO HUNTER": "CABANA DO CAÇADOR",
    "LUMBERMILL GROVE": "BOSQUE DA SERRARIA",
    "MEDICINA CABINET": "ARMÁRIO DE REMÉDIOS",
    "MILL STORES": "ESTOQUE DA SERRARIA",
    "MINESHAFT ENTRADA": "ENTRADA DA MINA",
    "PLANADOR DE MINESHAFT": "PLANEJADOR DA MINA",
    "SLOTS INGREDIENTES": "ESPAÇOS DE INGREDIENTES",
    "Town Rank desbloqueia mais lugares de guarda. Os residentes mantêm sua casa e aparecem no turno deles.":
        "O nível da cidade desbloqueia mais postos de guarda. Os moradores permanecem em casa e aparecem no turno deles.",
    "Town Rank desbloqueia mais lugares de guarda. Os residentes mantêm sua casa e aprendem habilidades ao mudar de serviço.":
        "O nível da cidade desbloqueia mais postos de guarda. Os moradores mantêm sua casa e aprendem habilidades ao mudar de função.",
    "Use o modo MineShaft Plan da equipe de construção para escolher o solo em frente à rocha. Defina a direcção e o comprimento, depois reveja o túnel aqui. A escavação começa um quarteirão à frente daquele terreno. Você pode planejar através de rocha sólida sem chegar ao extremo.":
        "Use o modo Planejar mina da equipe de construção para escolher o terreno diante da rocha. Defina a direção e o comprimento e depois revise o túnel aqui. A escavação começa um bloco à frente desse terreno. É possível planejar através de rocha sólida sem alcançar a extremidade.",
    "Wren's Stable": "Estábulo da Wren",

    # Traducoes literais ou truncadas muito visiveis
    "A SUA APENAS AINDA": "SEU NOVO MORADOR",
    "A SUA FLASCA": "SEU FRASCO",
    "CAULDRON DO ALQUEMISTA": "CALDEIRÃO DO ALQUIMISTA",
    "CONSTRUÇÃO DE UPGRADES": "MELHORIAS DA CONSTRUÇÃO",
    "ESCOLHA O QUE DIGAR": "ESCOLHA O QUE ESCAVAR",
    "ESCOLHA UM DOM MOVE-IN": "ESCOLHA UM PRESENTE DE BOAS-VINDAS",
    "ESCOLHA UMA GEMSTONA": "ESCOLHA UMA GEMA",
    "ESQUECEU NA SUA EMBALAGEM": "ESQUECIDO NA MOCHILA",
    "ESPOLAS DE LODGE": "ESPÓLIOS DA CABANA",
    "FINAL E À ESPERANÇA": "PRONTOS E AGUARDANDO",
    "Frasco de actualização": "Melhorar frasco",
    "Frasco de artesanato": "Fabricar frasco",
    "Frasco de enchimento": "Encher frasco",
    "INGREDIENTES & DIVULGAÇÕES": "INGREDIENTES E REVELAÇÕES",
    "MATERIAL POR LOTE": "MATERIAIS POR LOTE",
    "NO BENCH": "NA BANCADA",
    "O GROVE CANTO": "RECANTO DO BOSQUE",
    "ORDEM DE TAXA": "ORDEM DAS TAREFAS",
    "OS SEUS CORPOS": "SUAS MOCHILAS",
    "OUTUBRO POR LOTE": "PRODUÇÃO POR LOTE",
    "PESSOAL DA POP": "EQUIPE DA LOJA",
    "PERFIL DE VILAGER": "PERFIL DO MORADOR",
    "PLANTURA LIVRE": "PLANTIO LIVRE",
    "PRIORIDADE DO JARDIM": "PRIORIDADE DE CONSTRUÇÃO",
    "QUERIA ESTA SEMANA": "PROCURADOS ESTA SEMANA",
    "ROOTSTONES": "PEDRAS-RAIZ",
    "Salvage um para materiais": "Reciclar um para obter materiais",
    "Convidar para a Pousada": "Convidar para a Estalagem",
    "LUGAR UM CONSTRUMENTO": "POSICIONAR UMA CONSTRUÇÃO",
}


def main() -> int:
    changed_files = 0
    changed_values = 0
    for path in sorted(ROOT.rglob("*.ui")):
        text = path.read_text(encoding="utf-8-sig")
        updated = text
        for source, target in REPLACEMENTS.items():
            needle = f'"{source}"'
            count = updated.count(needle)
            if count:
                updated = updated.replace(needle, f'"{target}"')
                changed_values += count
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed_files += 1
    print(f"Arquivos alterados: {changed_files}")
    print(f"Ocorrencias corrigidas: {changed_values}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
