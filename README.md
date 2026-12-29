# Aetherhaven 5.0.4 — Tradução pt-BR

Tradução comunitária do **Aetherhaven 5.0.4**, de **Hexvane**, para português do Brasil. Mantida por [GabrielBarbosa0](https://github.com/GabrielBarbosa0).

O projeto está em revisão contínua, com ajustes a partir de testes em jogo. Os nomes próprios dos NPCs são preservados, como **Pepper Ashford**, **Gorruk Stonevein** e **Garren Vale**; cargos, diálogos e textos de interface são traduzidos.

[English overview](#english-overview) · [Histórico](CHANGELOG.md) · [Como contribuir](CONTRIBUTING.md)

## Download e instalação rápida

**[Baixar o instalador v0.1.2 — Windows x64](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/releases/download/v0.1.2/Aetherhaven-PTBR-Instalador.exe)** · [Notas da release](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/releases/tag/v0.1.2)

É necessário já ter o **Aetherhaven 5.0.4** instalado. **v0.1.2** é a versão deste projeto/instalador, não a versão do mod. **Não use o instalador v0.1:** ele pode gerar um JAR corrompido. Se já usou, restaure o backup criado antes de instalar uma versão mais recente.

1. Feche o Hytale e o servidor e faça seu backup habitual dos mundos.
2. Abra `Aetherhaven-PTBR-Instalador.exe`.
3. Use a detecção automática ou **Selecionar pasta** para indicar Hytale, UserData, Mods ou um mundo.
4. Marque as cópias desejadas, confirme que fechou o jogo e clique em **Instalar tradução**.
5. Confira os destinos antes de confirmar e reabra o jogo após a conclusão.

Não é necessário instalar Python, Java/JDK ou .NET para usar o executável. A busca é limitada a pastas conhecidas, sem varrer o disco inteiro. O instalador cria backups dos JARs e oferece restauração; não recria mundos nem altera o progresso salvo.

O executável não possui assinatura digital de editor. Consulte o [guia do instalador](installer/README.md) para conhecer as verificações, limitações e o procedimento de restauração. As instruções de geração abaixo são uma alternativa para quem deseja montar o pacote a partir dos fontes.

## Escopo e estado atual

- Diálogos, missões, itens, guias, edifícios, mensagens e interfaces.
- Textos fixos em arquivos `.ui` e em classes Java modificadas.
- Calendário localizado e horário no formato de 24 horas.
- Botões mais curtos, como **COLETAR**, **PREENCHER**, **ADICIONAR** e **DESBLOQUEAR**.
- Correções de seletores e eventos de interface afetados pela tradução, incluindo telas de necessidades e perfil.

Na auditoria de **29/12/2026**, todas as **11.065 chaves** das tabelas originais `en-US` tinham correspondência em pt-BR, incluindo **1.833 entradas referenciadas pelos diálogos**. Isso mede presença de chaves, não comprova qualidade de cada tradução nem ausência de inglês ou falhas em todas as situações do jogo.

A versão de referência é **5.0.4**. A compatibilidade com outras versões do mod não foi validada. Veja as mudanças recentes no [histórico](CHANGELOG.md).

## O que este repositório contém

`overlay/` reproduz os caminhos internos do JAR e reúne os arquivos alterados ou acrescentados: tabelas de idioma, interfaces, dados JSON, guias e classes `.class` modificadas. Portanto, este projeto inclui mais do que um pacote de idioma.

O JAR original e o JAR final não são versionados. O pacote traduzido é montado localmente usando sua cópia do original.

| Caminho | Finalidade |
| --- | --- |
| `overlay/` | Arquivos aplicados sobre o mod original |
| `patch_src/` | Código-fonte dos adaptadores Java de localização |
| `tools/` | Mapeamentos e ferramentas auxiliares |
| `installer/` | Instalador Windows em C#, testes e guia de uso |
| `build_mod.ps1` | Monta o JAR usando o original e o overlay |
| `audit_*.py` | Auditorias de cobertura e possíveis textos em inglês |
| `sync_*.py` | Sincronização de nomes de edifícios |

## Gerar o pacote

Requisitos: Windows com PowerShell, JDK com `jar.exe` no PATH e sua cópia de **Aetherhaven-5.0.4.jar**. Python não é necessário para montar o pacote; é usado pelas ferramentas auxiliares.

Na pasta do projeto:

```powershell
jar.exe --version
.\build_mod.ps1 -OriginalJar "C:\caminho\Aetherhaven-5.0.4.jar"
```

Saída padrão: `build/Aetherhaven-5.0.4-pt-BR.jar`. O script informa o SHA-256 ao terminar. Para escolher o destino:

```powershell
.\build_mod.ps1 -OriginalJar "C:\caminho\Aetherhaven-5.0.4.jar" -OutputJar ".\build\Aetherhaven-5.0.4-pt-BR.jar"
```

O script empacota as classes já presentes no overlay; ele **não recompila os fontes Java**. Mudanças em `patch_src/` precisam ser compiladas e refletidas no overlay antes de gerar um novo pacote.

## Instalar ou atualizar

**Interface gráfica (Windows x64):** baixe o executável na [release v0.1.2](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/releases/tag/v0.1.2). O [instalador em C#](installer/README.md) oferece busca em diretórios conhecidos, seleção manual de pasta, lista de backups e restauração. Ele aplica o overlay ao JAR instalado sem exigir Python/JDK ou instalação separada do .NET. Compatível com Aetherhaven **5.0.4**.

Para instalação manual:

1. Feche o jogo e o servidor, se houver.
2. Faça backup do mundo e do JAR que está em uso.
3. Copie o JAR gerado para a pasta de mods usada pelo seu perfil ou mundo.
4. Mova versões anteriores do Aetherhaven para uma pasta de backup fora da pasta de mods carregada, evitando duas cópias ativas.
5. Reabra o jogo e teste as telas e os diálogos.

A pasta exata depende da instalação. Atualizar o JAR não exige substituir ou recriar o mundo.

**Comportamento do idioma:** a montagem também copia as tabelas pt-BR para `en-US` dentro do JAR final, pois alguns fluxos consultam esse idioma diretamente. Este pacote é voltado a pt-BR; ele não preserva a alternância normal para inglês nesses textos.

**Mundos existentes:** nomes de construções comunitárias já importadas podem estar gravados no save e continuar em inglês após trocar o JAR. A ferramenta de sincronização para esses casos é descrita em [CONTRIBUTING.md](CONTRIBUTING.md). Ela não é executada automaticamente na instalação.

## Encontrou um problema?

Abra uma [issue](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/issues) com a versão do mod, o texto ou a tela afetada, o caminho para reproduzir e uma captura de tela. Para desconexões, inclua a mensagem de erro e o trecho relevante do log, removendo dados pessoais.

Relatos de inglês residual, nomes próprios alterados, botões cortados ou problemas de interface ajudam a revisão. Não há garantia de tradução perfeita ou de ausência de crashes.

## Créditos e licença

Aetherhaven é um mod de Hexvane. Esta tradução é comunitária e não é afiliada oficialmente ao autor do mod ou ao Hytale.

A [licença MIT](LICENSE) cobre as contribuições originais deste projeto, na medida dos direitos de seus contribuidores. Arquivos derivados do mod, incluindo classes e recursos modificados, continuam sujeitos aos direitos e condições dos respectivos autores; a licença deste repositório não concede direitos sobre o mod original.

## English overview

This is an unofficial **Brazilian Portuguese localization of Aetherhaven 5.0.4**, maintained by GabrielBarbosa0. It covers dialogue, quests, UI, guides, items and building text, while preserving NPC proper names.

The repository contains an overlay, localization tools and modified Java classes. It does not include the original or assembled mod JAR. Building requires your own original 5.0.4 JAR, PowerShell and a JDK providing `jar.exe`.

For Windows x64 users, [release v0.1.2](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/releases/tag/v0.1.2) includes a self-contained GUI installer with a backup list and restore option. Do not use v0.1: it can corrupt the mod JAR. Restore its backup before upgrading. It patches your installed Aetherhaven **5.0.4** JAR, searches only known folders, supports manual folder selection, and creates restorable backups. No separate Python, Java or .NET installation is needed to run it. Close the game and server first. The executable is unsigned; see the [installer guide](installer/README.md) for limitations. Project version v0.1.2 is distinct from mod version 5.0.4.

The build also mirrors pt-BR tables into en-US to handle hardcoded language fallbacks. It packages the existing overlay classes rather than compiling the Java helper sources.

Translation review and gameplay testing are ongoing. Full language-key coverage does not guarantee that every gameplay path is translated or free of bugs. Other mod versions have not been validated. Feedback and discussion about upstream integration are welcome.
