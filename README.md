# Aetherhaven 5.0.4 — Tradução pt-BR

Tradução comunitária do mod **Aetherhaven 5.0.4** para português do Brasil.

O projeto contém somente os arquivos alterados em relação ao mod original. O JAR original, cópias extraídas, builds, backups e caches de tradução não são versionados.

## O que foi traduzido

- todas as chaves presentes nos arquivos de idioma `en-US`;
- nomes e descrições de itens, missões, diálogos e interfaces;
- textos literais gravados diretamente nos arquivos `.ui`;
- calendário: ano, estações e horário no formato de 24 horas;
- padronização dos nomes de materiais e itens conforme o português do jogo.

O diretório `overlay/` reproduz a estrutura interna do JAR e contém apenas os arquivos modificados.

## Gerar o mod

É necessário ter o Java/JDK com o comando `jar.exe` disponível e possuir legalmente o arquivo original `Aetherhaven-5.0.4.jar`.

```powershell
.\build_mod.ps1 -OriginalJar "C:\caminho\Aetherhaven-5.0.4.jar"
```

O resultado será criado em `build/Aetherhaven-5.0.4-pt-BR.jar`.

## Instalação

Com o jogo fechado, copie o JAR gerado para a pasta de mods do perfil do Hytale e remova outras versões do Aetherhaven desse mesmo perfil para evitar carregamento duplicado.

## Ferramentas auxiliares

- `translate_missing_lang.py`: compara `en-US` e `pt-BR`, preserva placeholders e detecta chaves ausentes;
- `translate_ui_literals.py`: localiza e traduz textos escritos diretamente nas interfaces `.ui`;
- `patch_calendar_locale.py`: aplica a localização do calendário nas classes Java extraídas.
- `patch_workplace_ui.py`: traduz textos do cajado de construção gravados diretamente no bytecode Java.

Este é um projeto comunitário e não é afiliado aos autores do Aetherhaven ou do Hytale.
