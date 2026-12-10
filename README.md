# Projetos — Logística e Dados

Estudos e projetos de logística e dados de William Augusto da Cruz (Analista de Negócios — Manhattan Active WM, Logística, Supply Chain e Fulfillment).

> Os exemplos aqui são estudos e modelos — não usam dados reais de empresas, nem resultados confidenciais.

## Projeto funcional: Simulador Logística

Aplicação interativa em HTML/JavaScript, sem backend.

**Testar online:** [williamacruz.github.io/projetos-logistica-dados](https://williamacruz.github.io/projetos-logistica-dados/)

- **Calculadora de OTIF:** insira total de pedidos, entregues no prazo e completos — o programa calcula o OTIF e classifica o resultado.
- **Conferência de recebimento por ASN:** insira a quantidade prevista na ASN e a recebida — o programa mostra a divergência e o próximo passo.
- **Investigação de incidente no WMS:** escolha o sintoma — o programa mostra o roteiro de causa raiz.

Ver o arquivo: [index.html](https://github.com/WilliamAcruz/projetos-logistica-dados/blob/main/index.html)

## Novos projetos funcionais

Aplicações interativas em HTML/JavaScript, sem backend, com dados simulados.

- **Simulador de picking e slotting:** calcula distância, tempo e produtividade do turno e compara o slotting atual com o otimizado por curva ABC. **Testar online:** [williamacruz.github.io/projetos-logistica-dados/picking-slotting/](https://williamacruz.github.io/projetos-logistica-dados/picking-slotting/)
- **Calculadora de custo total por pedido:** compara CD distante x CD perto do cliente, com frete, armazenagem, estoque, mão de obra e custo de caixa do split payment. **Testar online:** [williamacruz.github.io/projetos-logistica-dados/custo-total/](https://williamacruz.github.io/projetos-logistica-dados/custo-total/)
- **Dashboard de inventário e divergências:** 14 SKUs simulados, acurácia de inventário, filtros e exportação em CSV. **Testar online:** [williamacruz.github.io/projetos-logistica-dados/inventario/](https://williamacruz.github.io/projetos-logistica-dados/inventario/)

## Sistema VBA de impressão de etiquetas em ZPL

Sistema em VBA (Excel) que gera etiquetas de expedição (OLPN), produto e palete em ZPL e envia para impressora Zebra. Ver a pasta [vba-zpl](https://github.com/WilliamAcruz/projetos-logistica-dados/tree/main/vba-zpl).

## Control Tower em Python (Streamlit)

Painel moderno de operações de CD: KPIs, gráficos interativos, filtros por período/turno/processo, alertas de gargalo e exportação em CSV. Ver a pasta [python-cd-control-tower](https://github.com/WilliamAcruz/projetos-logistica-dados/tree/main/python-cd-control-tower). **Testar online:** https://m4bqbqjgvklvk3m3u5he75.streamlit.app/ — Para rodar localmente: `pip install -r requirements.txt` e `streamlit run app.py`.

## Apps Power Apps

Dois aplicativos canvas do Microsoft Power Apps para operações de CD — dados simulados. Ver a pasta [power-apps](https://github.com/WilliamAcruz/projetos-logistica-dados/tree/main/power-apps).

- **Conferência de Recebimento por ASN** (`conferencia-recebimento.msapp`): consulta a ASN, contagem item a item e resumo de divergências. **Testar a prévia online:** [williamacruz.github.io/projetos-logistica-dados/power-apps/preview-conferencia/](https://williamacruz.github.io/projetos-logistica-dados/power-apps/preview-conferencia/)
- **Apontamento de Produtividade — Expedição** (`apontamento-produtividade.msapp`): registro por operador, turno e processo, com produtividade calculada e triagem de gargalos. **Testar a prévia online:** [williamacruz.github.io/projetos-logistica-dados/power-apps/preview-apontamento/](https://williamacruz.github.io/projetos-logistica-dados/power-apps/preview-apontamento/)

Para usar o app real, baixe o `.msapp` e importe no Power Apps (**Apps > Importar aplicativo de tela**).

## Projetos

### 1. Recebimento por ASN

- Fluxo de recebimento com ASN: conferência, paletização e endereçamento
- Pontos de atenção: divergência de quantidade, unidade de medida e direcionamento entre CDs
- Entregável: checklist do fluxo e exemplos de consultas SQL para acompanhar divergências de recebimento

### 2. Investigação de incidentes no WMS

- Método de investigação e causa raiz: tasks, OLPN/PPK, divergências de inventário, release e shipmentConfirm
- Como separar sintoma de causa: erro de separação, endereço, inventário ou fechamento de embarque
- Entregável: roteiro de investigação passo a passo

### 3. Indicadores operacionais

- Indicadores acompanhados: OTIF, capacidade, gargalos e desvios de expedição
- Leitura dos indicadores: o que olhar primeiro, como identificar o desvio e quando agir
- Entregável: estrutura de dashboard em Power BI (páginas, medidas e visuais sugeridos)

## Ferramentas

SQL, Power BI, Excel/VBA, SAP, IBM SCI-Cognos, Manhattan Active WM.

## Portfólio

Ver o repositório [portfolio-william-cruz](https://github.com/WilliamAcruz/portfolio-william-cruz).
