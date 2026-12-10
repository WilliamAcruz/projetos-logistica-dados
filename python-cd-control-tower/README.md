# Control Tower — Operações de Centro de Distribuição

Painel demonstrativo em Streamlit para acompanhamento da operação de um centro
de distribuição: volume, atingimento do plano, OTIF, produtividade, retrabalho
e triagem de gargalos.

> **Dados simulados e demonstrativos.** Nenhum dado real de empresa é usado.
> Os números são gerados com semente fixa e servem apenas para demonstrar o
> painel.

## O que o painel mostra

- **KPIs:** volume realizado, OTIF, produtividade (unidades/hora) e taxa de
  retrabalho, com classificação (Excelente, Atenção ou Crítico).
- **Visão geral:** planejado x realizado por processo e evolução diária do
  volume.
- **Produtividade:** produtividade por turno e por processo.
- **Expedição:** tendência diária do OTIF, com meta de 95%, e expedição por
  turno.
- **Gargalos:** processos com produtividade abaixo de 85% da média dos
  processos no recorte — uma triagem inicial, não prova de causa.
- **Filtros:** período, turno e processo, na barra lateral.
- **Ações:** atualizar os dados simulados, exportar os dados filtrados em CSV
  e baixar um relatório do período.

## Como rodar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

O painel abre no navegador, normalmente em `http://localhost:8501`.

## Publicar no Streamlit Community Cloud

1. Suba este repositório para o GitHub.
2. Em [share.streamlit.io](https://share.streamlit.io), crie um app apontando
   para o repositório, branch `main` e arquivo `app.py`.
3. O deploy instala as dependências de `requirements.txt` automaticamente.

## Testes

```bash
pip install pytest
pytest -q
```

Os testes cobrem os cálculos de OTIF, produtividade, retrabalho, detecção de
gargalos e a geração dos dados simulados.

## Tecnologias

Python, Streamlit, Pandas e Plotly.
