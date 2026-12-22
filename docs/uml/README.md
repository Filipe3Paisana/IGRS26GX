# Diagramas UML · ConferenceControl 2.0

Um diagrama por funcionalidade, com **os containers como participantes**. Cada seta é um pedido ou uma
resposta SIP (ou gNMI) que alguém tem de implementar. Os números F1, F2, … identificam cada mensagem.

- **DoD:** diagrama da Definition of Done, validado com as capturas reais em `tests/captures/`.
- **Proposta:** desenho feito a partir do enunciado, antes de existir código. O responsável revê-o e
  ajusta-o quando implementar, e depois junta as capturas.

| # | Diagrama | Cartão | Resp. | Estado |
|---|---|---|---|---|
| 00 | [Arquitetura: containers e protocolos](img/00-arquitetura.svg) | #2 | A | – |
| 01 | [Registo: diagrama de estados](img/01-registo-estados.svg) | #3 | A | DoD |
| 02 | [Registo e deregisto: sequência e transações (T01–T04)](img/02-registo-sequencia.svg) | #3 | A | DoD |
| 03 | [Chamada: sequência, diálogo, transações e Connection State View (T05)](img/03-chamada-sequencia.svg) | #4 | A | DoD |
| 04 | [Chamadas rejeitadas e CANCEL: transações, diálogo early e CSV (T06–T08)](img/04-chamadas-rejeitadas-sequencia.svg) | #4 | A | DoD |
| 05 | [Sala comum: sequência, diálogos, transações e Connection State View (T16–T18)](img/05-sala-comum-sequencia.svg) | #5 | B | DoD |
| 06 | [Acesso por PIN, alternativa ao domínio](img/06-pin-sequencia.svg) | #6 | B | Proposta |
| 07 | [Sala de equipa: diagrama de estados (abre com o 200 OK do SEMS)](img/07-sala-equipa-estados.svg) | #8, #9 | C | Proposta |
| 08 | [Sala de equipa: abrir e fechar (leader), 503, 403](img/08-sala-equipa-abrir-sequencia.svg) | #8 | C | Proposta |
| 09 | [Sala de equipa: pedido de acesso, # aceita, * rejeita, timeout, CANCEL, 486](img/09-sala-equipa-pedido-sequencia.svg) | #9 | C | Proposta |
| 10 | [KPIs: contagem e consulta por gNMI](img/10-kpi-gnmi-sequencia.svg) | #10, #11 | D | Proposta |

As imagens estão em `img/`, em SVG (para o GitHub) e em PNG (para anexar no Trello).

## Notação dos diagramas de sequência

Segue o exemplo do enunciado (secção 3.2, *Definition of Done* para conferência):

- **Transações** (barras vermelhas, à esquerda): uma por pedido, com o `branch` do Via de cada salto
  (terminal↔kamailio e kamailio↔destino, porque o Kamailio é um proxy com estado e acrescenta o seu Via).
  O comprimento da barra é a duração da transação: do pedido à resposta final (no INVITE com resposta de erro,
  até ao ACK, que usa o mesmo branch). O ACK a um 2xx é outra transação, com branch novo.
- **Diálogos** (barras azuis, à esquerda): identificados pelo `Call-ID`, `From tag` e `To tag`, do 1xx/2xx que
  os cria ao 200 OK do BYE (ou à resposta de erro que termina um diálogo early). REGISTER e MESSAGE não criam diálogo.
- **Connection State View** (caixas à direita, junto à mensagem em que o estado muda): o ponto ● é o serviço
  (Kamailio); cada linha é a ligação de média de um participante (R = SEMS ou o outro terminal):
  tracejada = a ser estabelecida (oferta SDP enviada), cheia = a média flui, sem linha e nome a cinzento = terminada.
- Nos diagramas com estado **Proposta**, os identificadores são simbólicos (como no exemplo do enunciado:
  `Tag501`, `z9hG4bK-51`...). Estão em variáveis no início de cada `.puml`: depois da captura do teste, basta trocar
  esses valores pelos reais e passar o diagrama a DoD. Nos diagramas DoD (02–04) são os das capturas `tests/captures/`.

## Containers

| Container | Endereço | Papel |
|---|---|---|
| `terminal_alice`, `terminal_bob` | `sipnet.alice`, `sipnet.bob` | Twinkle, utilizadores de acme.operador |
| `terminal_leader` | `sipnet.leader` | Twinkle com `sip:leader@acme.operador` (sala de equipa); envia o DTMF por SIP INFO |
| `terminal_manel` | `sipnet.manel` | Twinkle de `outro.operador` (testes do 403 e do acesso por PIN) |
| `kamailio` | `acme.operador:5060` | registrar e proxy; executa `src/kamailio.py` |
| `sems` | `sipnet.sems:5050` | servidor de conferências (salas `common` e `team`) |
| `gnmi` e base de KPIs (**a criar, D**) | – | servidor gNMI e armazenamento persistente |

## Editar e gerar as imagens

Os ficheiros `.puml` são texto (PlantUML). O estilo comum está em `_estilo.iuml` (inclui as faixas de diálogos e
transações e os procedimentos `$transacao`, `$dialogo`, `$csv` e `$legenda`). As caixas da Connection State View são
desenhos gerados por `csv.py` para `_csv.iuml`: para um estado novo, acrescentá-lo em `csv.py` e correr
`python3 docs/uml/csv.py`. Depois de editar, gerar de novo as imagens com Docker (não é preciso instalar nada):

```bash
docker run --rm -v "$PWD/docs/uml":/data plantuml/plantuml -tsvg -o img "/data/*.puml"
docker run --rm -v "$PWD/docs/uml":/data plantuml/plantuml -tpng -o img "/data/*.puml"
```

No VS Code, a extensão "PlantUML" (jebbs.plantuml) mostra a pré-visualização ao editar.
