# ConferenceControl 2.0 — Especificação dos indicadores de desempenho

**Estado** — Proposta para validação com a equipa e o Product Owner.
**Âmbito** — [Cartões #11 e #10 do Product Backlog](../backlog/product-backlog.md).

O [enunciado](../enunciado.pdf) pede métricas persistentes e não persistentes, uma especificação em YANG e acesso por gNMI. Apresenta como exemplos o total de conferências realizadas e as tentativas falhadas por indisponibilidade do servidor ou falha da rede. Os restantes indicadores complementam estes exemplos e permitem ao operador acompanhar a utilização das salas, as decisões do chefe de equipa e o controlo de acesso.

## 1. O que conta como conferência?

Propõe-se contar uma conferência por cada período de utilização contínua de uma sala. A conferência começa com a primeira entrada confirmada, mesmo que só haja um participante. Uma entrada fica confirmada quando o Kamailio recebe do servidor de conferências (SEMS) um `200 OK` em resposta ao `INVITE` inicial.

- **Sala comum** — A primeira entrada numa sala vazia inicia a conferência. A saída do último participante termina-a.
- **Sala de equipa** — A entrada do chefe de equipa abre a sala. A sua saída fecha-a, de acordo com o pressuposto do enunciado de que é o último a sair.

Cada diálogo confirmado representa uma participação. O primeiro `BYE` válido desse diálogo assinala a saída. As saídas atualizam a ocupação da sala e mantêm os valores acumulados dos contadores.

**Exemplo** — A Alice entra na sala comum e o Bob junta-se a ela. A Alice sai e volta a entrar enquanto o Bob permanece na sala. Registam-se três entradas e uma conferência. Se ambos saírem, a próxima entrada inicia a segunda conferência.

## 2. Catálogo de indicadores

Todos os indicadores são contadores cumulativos de leitura apenas, com valor inicial zero e tipo YANG proposto `uint64`. Cada evento elegível acrescenta uma unidade ao contador correspondente. O total é calculado a partir dos dois contadores por sala.

| Identificador lógico | Unidade | Evento de contagem | Exclusões |
|---|---|---|---|
| `conferencias_totais` | Conferências | Soma de `conferencias_comuns` e `conferencias_equipa` na mesma leitura. | Sem incremento independente. |
| `conferencias_comuns` | Conferências | Primeira entrada confirmada na sala comum vazia. | Entradas enquanto a sala estiver ocupada. |
| `conferencias_equipa` | Conferências | Entrada confirmada do chefe de equipa com a sala fechada. | Pedidos de abertura sem sucesso e entradas de outros membros. |
| `conferencias_falhadas` | Tentativas de entrada | Uma tentativa de entrada em qualquer sala termina sem sucesso por indisponibilidade do SEMS ou falha de rede no percurso até ao SEMS. | Recusa, sala fechada, pedido em espera, falta de resposta do chefe e cancelamento pelo utilizador. |
| `pedidos_aceites_leader` | Pedidos | A decisão `#` do chefe, recebida por SIP `INFO`, é aplicada a um pedido pendente. | Teclas sem pedido válido e entrada do próprio chefe. |
| `pedidos_recusados_leader` | Pedidos | A decisão `*` do chefe é aplicada a um pedido pendente e origina `603 Decline`. | Rejeições automáticas e decisões tardias. |
| `pedidos_sem_resposta_leader` | Pedidos | Termina o prazo de decisão de um pedido ainda pendente. | Pedidos cancelados ou já decididos e expiração do prazo de resposta do SEMS. |
| `registos_rejeitados` | Pedidos | O filtro de domínio rejeita um `REGISTER` com `403 Forbidden`, incluindo pedidos de cancelamento do registo. | Outros motivos de rejeição e outros métodos SIP. |
| `pedidos_dominio_externo` | Pedidos | O filtro de domínio rejeita com `403 Forbidden` um pedido de outro método, incluindo chamadas fora das salas. | `REGISTER`, `ACK` e rejeições por outros motivos. |

### Regras de contagem

- Identificar cada transação SIP pelo ramo do primeiro `Via`, pelo endereço de origem indicado nesse `Via` e pelo método. Identificar cada diálogo pelo `Call-ID` e pelas etiquetas de `From` e `To`, tendo em conta o sentido da mensagem.
- Contar cada evento uma única vez, mesmo com retransmissões ou processamento simultâneo. Um novo `INVITE` dentro de um diálogo existente não constitui uma entrada.
- Atribuir a cada pedido de autorização, no máximo, um resultado entre aceitação, recusa e ausência de resposta. Um cancelamento anterior à decisão não incrementa nenhum destes três contadores.
- Distinguir a decisão do chefe do resultado da entrada. Se o chefe aceitar e o SEMS estiver indisponível, incrementam-se tanto `pedidos_aceites_leader` como `conferencias_falhadas`.
- Para classificar uma falha, verificar a origem e a fase da transação. São exemplos um `503` do SEMS por indisponibilidade, um erro de transporte ou a ausência de resposta do SEMS até ao fim do prazo. O `503` gerado localmente por a sala estar fechada fica excluído. Um código de resposta isolado é insuficiente.

As falhas medem tentativas individuais, incluindo entradas em conferências já iniciadas. Por isso, dividir as falhas pela soma das falhas e das conferências realizadas não produz uma taxa de insucesso das entradas.

## 3. Armazenamento e consulta

Propõe-se manter duas cópias dos mesmos valores acumulados para todo o serviço.

| Cópia | Comportamento proposto |
|---|---|
| Não persistente | Memória partilhada pelos processos do Kamailio. Os incrementos concorrentes devem preservar todos os eventos válidos. |
| Persistente | Conserva os valores após o reinício do serviço. Na primeira execução, os contadores começam a zero. Nos arranques seguintes, a cópia em memória é reposta a partir dos valores guardados. |

A consulta por gNMI `Get` deve devolver os valores acumulados sem os alterar. O total deve corresponder à soma das salas na mesma leitura. Propõe-se usar a cópia persistente como fonte da consulta. O reinício do serviço e a mudança de dia não repõem os contadores a zero. Uma falha de leitura deve ser assinalada ao operador, sem apresentar zeros como se fossem medições válidas.

O [modelo YANG](conference-control-kpi.yang) define os nove indicadores como dados de estado (`config false`) em `/conference-control/kpis`. O suporte de `Subscribe` fica por decidir.

### Persistência em SQLite

O Kamailio guarda a base de dados em `/var/lib/conference-control/kpis.db` no volume Docker `kpi-data`. A variável `KPI_DB_PATH` define o caminho. Na sua ausência, o módulo usa `kpis.db` na pasta de trabalho. Eliminar o volume apaga o histórico.

A tabela `kpis` contém uma linha por contador de base. A coluna `nome` é a chave primária e `valor` contém a representação decimal em texto para preservar toda a gama de `uint64`. O total de conferências é calculado na leitura. Apenas uma instância do Kamailio e os respetivos processos devem escrever nesta base de dados. Cada incremento atualiza a memória após a confirmação da transação. Se a escrita falhar, o módulo propaga o erro e mantém o valor anterior em memória.

Para testar a recuperação com bases de dados temporárias, executar `python3 -m unittest discover -s tests -p "test_kpi*.py" -v` na raiz do projeto. O teste `test_reinicio` usa dois intérpretes Python independentes. O teste `test_quatro_processos` compara os valores em memória com os recuperados após os incrementos concorrentes.

## 4. Critérios de aceitação propostos

Os cenários seguintes são testes a executar. Registar os valores antes e depois de cada cenário, isolar o tráfego de teste e guardar as consultas gNMI e as capturas SIP correspondentes. Salvo indicação em contrário, os restantes contadores devem manter-se inalterados.

| Cenário | Variação esperada |
|---|---|
| Alice e Bob entram na sala comum vazia, saem ambos e Alice volta a entrar. | +2 conferências comuns e +2 no total. |
| O chefe abre a sala de equipa, sai e volta a abri-la (extensão de T10). | +2 conferências de equipa e +2 no total. |
| Com a sala aberta, o chefe aceita um pedido e recusa outro (T11 e T12). | +1 pedido aceite e +1 recusado. |
| Um pedido expira e outro é cancelado antes da decisão (T13 e T14). | +1 pedido sem resposta. |
| Um membro tenta entrar com a sala fechada (T09). | Sem alterações, apesar do código 503. |
| O chefe aceita um pedido, mas a tentativa de entrada falha por indisponibilidade do SEMS. | +1 pedido aceite e +1 tentativa falhada. |
| O filtro rejeita um registo e um pedido de entrada de domínio externo (T02 e T17). | +1 registo rejeitado e +1 pedido de domínio externo. |
| O SEMS retransmite o mesmo 200 OK da primeira entrada na sala comum. | +1 conferência comum e +1 no total, incluindo a resposta original. |
| Dois processos tratam em simultâneo os primeiros dois diálogos da sala comum vazia. | +1 conferência comum e +1 no total. |
| Consultar duas vezes, reiniciar o serviço sem sessões ativas e voltar a consultar. | Valores idênticos nas três leituras e nas duas cópias após a reposição. |

## 5. Pontos a validar antes da implementação

1. Confirmar a contagem desde a primeira entrada, a delimitação das falhas técnicas e a reposição dos acumulados após um reinício: considerar  como `0` ocupação.
2. Acordar como reconciliar a ocupação das salas se faltar um `BYE` ou se o Kamailio reiniciar com sessões ativas: considerar  como `0` ocupação.
3. Articular com os responsáveis pela sinalização a deteção da primeira entrada e da última saída na [sala comum](../../src/sala_comum.py), a classificação das [falhas da sala de equipa](../../src/sala_equipa.py) e a exclusão de `ACK` no [filtro de domínio](../../src/kamailio.py).
4. Uniformizar o nome `conferencias_comuns` com o [diagrama de monitorização](../uml/10-kpi-gnmi-sequencia.puml), que usa `conferencias_comum`. Preservar a interface existente de [kpi.py](../../src/kpi.py) e os restantes contadores usados pelos módulos SIP, mesmo quando ficam fora deste catálogo.
