# Instalador Windows — versão 0.1.2

Interface em C# / Windows Forms para aplicar a tradução ao **Aetherhaven 5.0.4** já instalado. O executável contém o overlay, mas não contém o mod original. Não requer Python, Java ou instalação separada do .NET quando publicado conforme abaixo.

## Uso

Baixe `Aetherhaven-PTBR-Instalador.exe` nos arquivos da [release v0.1.2](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/releases/tag/v0.1.2). Não é preciso baixar o ZIP de código-fonte nem compilar para usar essa versão publicada. Se usou a v0.1, restaure o backup anterior primeiro: essa versão pode gerar um JAR corrompido.

1. Feche o Hytale e o servidor. Faça também seu backup habitual dos mundos.
2. Abra `Aetherhaven-PTBR-Instalador.exe`.
3. Use a detecção automática ou **Selecionar pasta**. Você pode escolher Hytale, UserData, Mods ou a pasta de um mundo.
4. Marque as cópias do Aetherhaven que deseja traduzir, confirme que fechou o jogo e clique em **Instalar tradução**.
5. Confira os caminhos na confirmação. Reabra o jogo após a conclusão.

A detecção verifica somente `Hytale` em AppData, LocalAppData e Program Files, além de `Games/Hytale` e `Hytale` na raiz dos discos locais fixos. Dentro dessas pastas verifica Mods, UserData/Mods e mods dos mundos diretamente em Saves ou UserData/Saves. **Não há busca recursiva pelo armazenamento inteiro**, nem coleta/envio de arquivos. Instalações em outros caminhos precisam de seleção manual.

O instalador substitui somente os JARs selecionados, mantendo seus nomes. Não recria mundos nem altera seus arquivos de progresso. O manifesto instalado é preservado; as tabelas pt-BR são espelhadas em en-US para o fallback usado pela tradução.

## Segurança e restauração

- Confere identidade `Hexvane/Aetherhaven` e versão exata `5.0.4` pelo manifesto.
- Recusa cópias duplicadas do mod na mesma pasta, JARs assinados e entradas ZIP duplicadas.
- Monta e verifica um arquivo temporário antes da substituição atômica.
- Guarda o JAR anterior e `backup.json` em `Aetherhaven-ptBR-backups`, ao lado da pasta que contém o mod (fora de Mods).
- **Ver backups / restaurar** lista os backups relacionados ao JAR selecionado, incluindo JARs guardados manualmente na pasta de backups. Mostra data e caminho antes da confirmação. Os backups automáticos conferem a integridade e recusam sobrescrever um JAR alterado desde a instalação. A versão substituída também é guardada.
- Para voltar ao mod original, selecione uma cópia original que esteja na pasta de backups. O instalador não cria uma cópia original a partir de uma versão já traduzida; confira o caminho do arquivo antes de restaurar.
- Cada destino é uma operação independente. Se houver falha/cancelamento, destinos anteriores já concluídos permanecem traduzidos e têm seus próprios backups.
- O cancelamento é observado entre etapas; aguarde terminar antes de fechar.

A conferência da versão não garante compatibilidade com outras modificações feitas no mesmo JAR. Use uma cópia confiável do mod. A detecção de processo não identifica necessariamente servidores iniciados como `java.exe`; feche-os manualmente. Esta primeira versão ainda precisa de validação de uso e gameplay em outras máquinas. O executável não possui assinatura digital de editor.

## Desenvolvimento

Requer Windows e SDK .NET 10. Na raiz do repositório:

```powershell
dotnet run --project installer/Tests/Installer.Tests.csproj -c Release -- .
dotnet publish installer/App/Aetherhaven.Installer.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:EnableCompressionInSingleFile=true -p:DebugType=None -o build/installer/win-x64
```

Os testes usam pastas temporárias isoladas, verificam os recursos embutidos e renderizam a janela em `build/installer-preview.png`. Se `original/Aetherhaven-5.0.4.jar` existir, também testam instalação/restauração em uma cópia dele. Não modificam os JARs do jogo. As pastas temporárias são informadas no console e mantidas para inspeção.

O overlay é embutido na compilação: gere um novo executável após atualizar a tradução. O binário gerado fica em `build/installer/win-x64/Aetherhaven-PTBR-Instalador.exe`. Distribuição pública deve respeitar os direitos do autor sobre os arquivos derivados do mod; a licença dos fontes do instalador não concede direitos sobre conteúdo de terceiros.
