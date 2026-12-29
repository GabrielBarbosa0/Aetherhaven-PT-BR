# Histórico

## 2026-12-29 — Instalador v0.1.2

- Lista visual dos backups do JAR selecionado, com data, caminho e estado de restauração.
- Permite restaurar também um JAR original guardado manualmente na pasta de backups, preservando a versão atual em novo backup.

## 2026-12-29 — Correção do instalador v0.1.1

- Corrige a montagem do JAR: a v0.1 podia deixar cabeçalhos ZIP inválidos e impedir o carregamento dos recursos do mod.
- Reconstrói o arquivo em vez de atualizá-lo no lugar e lê todas as entradas antes de substituir o JAR instalado.
- Para quem usou a v0.1, restaure o backup original antes de instalar a v0.1.1.

## 2026-12-29 — Instalador Windows 0.1.0

- Interface C# / Windows Forms, com publicação autocontida para Windows x64.
- Detecção limitada a pastas conhecidas, seleção manual e escolha das cópias do mod nos mundos.
- Validação de Aetherhaven 5.0.4, backup, substituição atômica e restauração com conferência de integridade.
- Testes automatizados com arquivos isolados; sem modificar os arquivos reais do jogo.
- Guia de uso e compilação em `installer/README.md`. Validação em jogo e em outras máquinas permanece necessária.

## 2026-12-29 — Revisão da tradução para Aetherhaven 5.0.4

Estado funcional registrado no commit [6cfb188](https://github.com/GabrielBarbosa0/Aetherhaven-PT-BR/commit/6cfb188).

- Revisão de nomes próprios dos NPCs em diálogos, tabelas de nomes e referências textuais, incluindo Pepper Ashford, Gorruk Stonevein e Garren Vale.
- Ajustes em botões de coleta, preenchimento e produção para reduzir textos cortados.
- Tradução de títulos de interfaces, mensagens e nomes de edifícios usados como fallback.
- Correções de identificadores técnicos e eventos de UI afetados pela tradução.
- Adaptadores de rótulos para profissões e produção.
- Sincronização de nomes de construções do overlay e ferramenta opcional para construções comunitárias já importadas.
- Espelhamento das tabelas pt-BR em en-US durante a montagem para fluxos que consultam o idioma diretamente.

Validação disponível: montagem do JAR concluída e auditoria com 11.065 de 11.065 chaves de idioma presentes, incluindo 1.833 entradas referenciadas por diálogos. A revisão em jogo continua; esses resultados não equivalem a testar todos os caminhos do mod.

## Preparação da documentação pública

- README com instalação, requisitos, limitações, créditos e resumo em inglês.
- Orientações para contribuir, preservar IDs técnicos e relatar problemas.
- Auditoria de inglês residual com diretórios de mundos opcionais via `--world-root`, substituindo caminhos pessoais fixos.
- Mensagens de apresentação em inglês e português.
