# Contribuir com a tradução

Relate problemas ou proponha alterações nas [issues](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/issues) e pull requests. Informe a versão original do mod e os passos para encontrar o texto.

## Critérios de tradução

- Preserve nomes próprios dos NPCs, incluindo sobrenomes.
- Traduza cargos, descrições e textos visíveis ao jogador.
- Preserve chaves de idioma, IDs, nomes de classes, seletores de UI, ações de eventos e caminhos de recursos. Uma palavra em inglês pode ser um identificador técnico.
- Preserve placeholders e marcações de formatação.
- Prefira botões curtos e confirme a legibilidade na tela.

## Auditorias

Use Python 3.10 ou superior. Os comandos abaixo usam a biblioteca padrão. Coloque sua cópia do mod em `original/Aetherhaven-5.0.4.jar`, caminho esperado pelas auditorias:

```powershell
python .\audit_translation_coverage.py
python .\audit_dialogue_lang.py
python .\audit_residual_english.py lang ui json
```

Os relatórios são heurísticos: nomes próprios, termos técnicos e textos de diagnóstico podem aparecer como inglês. Revise os resultados antes de alterar qualquer coisa. Um relatório sem chaves ausentes não substitui testes no jogo.

Para incluir dados de um mundo na auditoria, passe explicitamente a pasta de dados do mod. A leitura é opcional e não altera o save:

```powershell
python .\audit_residual_english.py --world-root "C:\caminho\mundo\mods\Hexvane_Aetherhaven"
```

## Edifícios e saves

`sync_building_display_names.py` atualiza os nomes de fallback nos JSON de edifícios do overlay a partir das tabelas pt-BR.

`sync_world_community_display_names.py` altera diretamente o `displayName` de arquivos de construções comunitárias conhecidos. Seu mapeamento é específico e não cobre qualquer construção importada. Com o jogo fechado e um backup do mundo, informe a pasta que contém esses JSON:

```powershell
python .\sync_world_community_display_names.py "C:\caminho\pasta-dos-json-de-construcoes"
```

Arquivos ausentes no relatório podem indicar que o mundo não possui aquelas construções. Não execute essa ferramenta indiscriminadamente em outros saves.

## Scripts de manutenção

Os scripts `translate_*.py`, `patch_*.py` e `fix_*.py` são ferramentas de manutenção, não passos obrigatórios de instalação. Alguns alteram arquivos, dependem de conteúdo extraído ou utilizam serviços de tradução. Leia o script e seus argumentos antes de executá-lo.

`build_mod.ps1` monta o pacote com o overlay existente. Para alterações nos adaptadores Java, atualize também as classes correspondentes em `overlay/`; editar apenas `patch_src/` não muda o JAR final.

Ao revisar correções de UI, confira a correspondência entre os seletores e os elementos existentes. Teste no jogo os fluxos afetados, em especial abrir necessidades, ver perfil e navegar entre abas. Não traduza identificadores para corrigir apenas sua aparência no código.

Não inclua JARs originais, builds, saves, backups, credenciais ou logs pessoais nos commits. A licença das contribuições originais não substitui os direitos sobre arquivos derivados do mod.
