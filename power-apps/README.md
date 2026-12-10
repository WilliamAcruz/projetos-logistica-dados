# Projetos — Power Apps

Dois aplicativos canvas do Microsoft Power Apps, criados para operações de
centro de distribuição (logística / WMS). Dados simulados para demonstração —
nenhum dado real de empresa é usado.

## 1. Conferência de Recebimento por ASN

**Arquivo:** `conferencia-recebimento.msapp`

App de conferência de recebimento por ASN: consulta os itens previstos,
registra a contagem e resume as divergências.

**Telas:**
- **Inicio** — ASNs aguardando, divergências registradas e lista de ASNs
  para consultar.
- **Consultar ASN** — busca pelo número da ASN e lista os itens previstos
  (SKU, descrição e quantidade).
- **Contagem** — contagem item a item (previsto x contado) com salvamento.
- **Resumo Divergencias** — itens com divergência (falta/sobra) e os
  próximos passos (reconferir, registrar no WMS, acionar o fornecedor).

## 2. Apontamento de Produtividade — Expedição

**Arquivo:** `apontamento-produtividade.msapp`

App de apontamento de produtividade da expedição: registro por operador,
turno e processo, com resumo do dia e triagem de gargalos.

**Telas:**
- **Inicio** — volume do dia, produtividade média, apontamentos de hoje.
- **Apontar** — seleção de operador, turno e processo, volumes produzidos
  e horas trabalhadas; calcula a produtividade (un/h) na hora e mostra a
  meta do processo.
- **Resumo Diario** — apontamentos do dia com produtividade e meta atingida.
- **Gargalos** — processos com produtividade abaixo de 85% da meta.

## Como importar no Power Apps

1. No Power Apps Studio, vá em **Apps > Importar aplicativo de tela**.
2. Selecione o arquivo `.msapp` e conclua a importação.
3. Os dados de demonstração já vêm carregados nas coleções do app
   (`App.OnStart`) — não é preciso conectar nenhuma fonte de dados.

## Código-fonte

As pastas `conferencia-recebimento-src/` e
`apontamento-produtividade-src/` contêm o código-fonte dos apps no formato
de origem do Power Apps (YAML + JSON). Para gerar o `.msapp` novamente:

```bash
pip install pillow
python3 build.py
```

O script usa o Power Platform CLI (`pac canvas pack`). Os arquivos
`.msapp` prontos para importar estão na raiz desta pasta.
