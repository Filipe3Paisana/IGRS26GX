# Modelo YANG dos KPIs – Responsável: D

A [especificação dos indicadores de desempenho](kpis.md) apresenta as regras de contagem e os critérios de aceitação propostos para os cartões #11 e #10.

O [módulo YANG 1.1](conference-control-kpi.yang) define nove indicadores obrigatórios do tipo `uint64`, todos de leitura apenas. O caminho `/conference-control/kpis` agrupa os indicadores. Para consultar um indicador individual por gNMI, acrescenta-se o identificador do catálogo, por exemplo `/conference-control/kpis/conferencias_totais`.

O serviço deve calcular o total a partir dos valores das duas salas na mesma leitura. A validação do modelo não verifica este cálculo nem o funcionamento do servidor gNMI.

## Validação do modelo

A partir da raiz do repositório, com o `pyang` instalado, executar os seguintes comandos.

```sh
pyang --strict --canonical -Werror docs/yang/conference-control-kpi.yang
pyang -f tree docs/yang/conference-control-kpi.yang
```

Em 21 de dezembro de 2026, o `pyang` 2.7.1 validou a revisão de 2026-12-21 sem erros nem avisos. A árvore gerada confirmou que os nove identificadores coincidem com os do catálogo e que todas as folhas são de leitura apenas (`ro`).
