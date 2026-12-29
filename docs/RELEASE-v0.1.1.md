# Aetherhaven PT-BR v0.1.1

Correção urgente do instalador Windows. A v0.1 podia produzir um JAR com cabeçalhos ZIP inválidos, causando falha de validação de recursos ao abrir o mundo. A v0.1.1 reconstrói o JAR e verifica todas as entradas antes de substituir o arquivo instalado.

**Se você usou a v0.1:** feche o Hytale, restaure o `backup.json` que ela criou e só então execute o instalador v0.1.1. Não tente aplicar a v0.1.1 diretamente sobre o JAR corrompido.

Baixe `Aetherhaven-PTBR-Instalador.exe` nos arquivos desta release. Requer Aetherhaven 5.0.4 instalado; o executável é para Windows x64 e não requer Python, Java ou .NET separado.

O reparo passou por 18 verificações automatizadas, incluindo leitura integral de uma cópia do JAR real e restauração byte por byte. Ainda depende de validação em jogo e em outras máquinas. Tradução comunitária não oficial; Aetherhaven pertence a Hexvane.
