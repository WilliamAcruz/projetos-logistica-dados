# Sistema de Impressão de Etiquetas em ZPL — VBA

Sistema em VBA para gerar e imprimir etiquetas de logística em ZPL (Zebra Programming Language), a linguagem das impressoras térmicas Zebra.

Gera três tipos de etiqueta:

- **Expedição** — com OLPN em código de barras Code 128, número do pedido, destinatário, peso e volumes.
- **Produto** — com SKU, descrição, quantidade e código de barras Code 128.
- **Palete** — com código SSCC, quantidade total e endereço de armazenagem.

> Todos os dados de exemplo são simulados e demonstrativos. Nenhum dado real de empresa foi utilizado.

## Estrutura do projeto

```
vba-zpl/
├── README.md
├── src/
│   ├── ModZPL.bas        — Geração do código ZPL das etiquetas
│   ├── ModImpressao.bas  — Envio do ZPL para a impressora (API Winspool) e gravação em arquivo .zpl
│   └── ModPlanilha.bas   — Geração em lote a partir da planilha "Etiquetas", com log na planilha "Log"
└── exemplo/
    ├── dados-exemplo.csv      — 5 linhas de exemplo para a planilha "Etiquetas"
    └── etiqueta-exemplo.zpl   — Saída ZPL de uma etiqueta de expedição, no mesmo formato gerado pelo ModZPL
```

## Requisitos

- Microsoft Excel para Windows com macros habilitadas.
- Impressora Zebra com suporte a ZPL (ex.: série ZT200, ZT400, ZD400) instalada no Windows.
- Etiquetas 4 x 6 polegadas (101,6 x 152,4 mm), impressão a 203 dpi.
- Não requer referências externas: apenas VBA padrão e a API Winspool do Windows.

## Como importar os módulos no Excel

1. Abra o Excel e pressione `Alt + F11` para abrir o Editor do Visual Basic.
2. No menu, clique em **Arquivo > Importar Arquivo**.
3. Importe os três arquivos, um de cada vez:
   - `src/ModZPL.bas`
   - `src/ModImpressao.bas`
   - `src/ModPlanilha.bas`
4. Salve o arquivo do Excel como **Pasta de Trabalho Habilitada para Macro (.xlsm)**.

## Como usar

### Gerar etiquetas em lote a partir da planilha

1. Crie uma planilha chamada **Etiquetas** com o cabeçalho na linha 1:

   | Tipo | OLPN | Pedido | Destinatario | SKU | Descricao | Quantidade | Peso | Volumes | Endereco |
   |---|---|---|---|---|---|---|---|---|---|
   | EXPEDICAO | 789123456000000001 | 100234 | Distribuidora Horizonte Ltda | | | | 12,5 | 1 de 2 | |
   | PRODUTO | | | | SKU-1001 | Camiseta basica algodao preta M | 48 | | | |
   | PALETE | 789123456000000003 | | | | | 500 | | | A01-B02-C03 |

   O arquivo `exemplo/dados-exemplo.csv` traz 5 linhas prontas nesse formato (separador `;`).

2. No Editor do Visual Basic, execute a macro `GerarEtiquetasDaPlanilha`.
3. Escolha a pasta de destino. Um arquivo `.zpl` é gerado por linha.
4. O resultado de cada linha é registrado na planilha **Log** (criada automaticamente quando não existir), com data/hora, tipo, identificador e status.

### Imprimir uma etiqueta direto na impressora

```vba
Dim codigo As String
codigo = ModZPL.GerarEtiquetaExpedicao("789123456000000001", "100234", _
    "Distribuidora Horizonte Ltda", "12,5", "1 de 2")

ModImpressao.ImprimirZPL "ZDesigner ZT230-203dpi ZPL", codigo
```

O nome da impressora é o nome exibido no Windows (Painel de Controle > Dispositivos e Impressoras). O envio usa a API Winspool com o tipo de documento `RAW`, para o ZPL chegar intacto à impressora.

### Gravar o ZPL em arquivo

```vba
ModImpressao.SalvarZPL codigo, "C:\Etiquetas\etiqueta-001.zpl"
```

O arquivo `.zpl` pode ser enviado à impressora por outro meio (por exemplo, copiado para a porta da impressora ou enviado pelo Zebra Setup Utilities).

## Como o ZPL é gerado

- Cada etiqueta começa com `^XA` e termina com `^XZ`.
- `^PW812` e `^LL1218` definem o tamanho 4 x 6 polegadas a 203 dpi.
- `^FO` posiciona cada campo, `^FD` define o texto e `^FS` encerra o campo.
- `^BCN` gera o código de barras Code 128 do OLPN, do SKU ou do SSCC.
- A função `EscaparZPL` substitui os caracteres de controle do ZPL (`^`, `~` e `\`) antes de inseri-los nos campos de dados, para que o texto não quebre o código.

O arquivo `exemplo/etiqueta-exemplo.zpl` mostra a saída completa de uma etiqueta de expedição, gerada no mesmo formato da função `GerarEtiquetaExpedicao`.

## Tecnologias

VBA (Excel), ZPL (Zebra Programming Language), API Winspool do Windows, Manhattan Active WM (contexto de operação logística).
