# IGRS 2026/27 – ConferenceControl 2.0 (Grupo 10)

Serviço suplementar de conferência sobre SIP, implementado em Python para Kamailio
(KEMI, módulo `app_python3`), com KPIs modelados em YANG e expostos via gNMI.

Enunciado: [docs/enunciado.pdf](docs/enunciado.pdf)

## Equipa e responsabilidades

| Pessoa | Área | Módulo |
|---|---|---|
| A – Filipe | Infra, registo, chamadas básicas, GRL, coordenação | `src/kamailio.py`, `src/registo.py`, `src/config.py`, `src/encaminhamento.py` |
| B – Leonel | Sala comum, validação por PIN | `src/sala_comum.py`, `src/pin.py` |
| C – Tchang | Sala de equipa (leader, MESSAGE, DTMF) | `src/sala_equipa.py` |
| D – Sérgio | KPIs, YANG, gNMI | `src/kpi.py`, `docs/yang/`, `gnmi/` |

## Estrutura

```
compose.yaml    ambiente Docker do projeto (baseado nos labs #3/#4 + SEMS do lab #5)
config/         kamailio.cfg, sems.conf e perfis Twinkle dos terminais
src/            código Python KEMI (um módulo por funcionalidade)
  config.py     constantes partilhadas (DOMINIO, AoR das salas, servidor de conferências)
  encaminhamento.py  funções partilhadas de encaminhamento (ex.: enviar para o SEMS)
docs/grl/       diagrama GRL (grl.png, gerado por grl.py; explicação em README.md)
docs/backlog/   Product Backlog (User Stories + Story Points)
docs/sprintN/   Sprint Backlog, Definition of Ready/Done, diagramas
docs/yang/      modelo YANG dos KPIs
docs/uml/       diagramas UML (PlantUML) de todas as funcionalidades
gnmi/           servidor gNMI
gnmic-client/   cliente gnmic e exemplos de consulta
tests/          descrição dos testes (.md), cliente SIP de teste e capturas .pcap
labs/           ficheiros originais dos labs #3, #4 e #5 (referência)
```

## Ambiente de desenvolvimento

Pré-requisitos: Docker Desktop, as imagens `twinkle:igrs_2026` e `sems:igrs_2026` e, para os terminais Twinkle, um servidor X (XQuartz) como nos labs.

```bash

# Build the local images if needed
docker build -f labs/lab5/sems.dockerfile -t sems:igrs_2026 labs/lab5
docker build -f labs/lab2/twinkle.dockerfile -t twinkle:igrs_2026 labs/lab2

docker compose up -d kamailio sems          # proxy/registrar + servidor de conferências
docker compose logs -f kamailio             # ver os logs do script Python
docker compose restart kamailio             # recarregar depois de alterar src/
docker compose --profile terminais up -d    # (opcional) terminais Twinkle alice/bob/leader/manel



# basic setup order:
docker compose up -d kamailio sems 
docker compose --profile terminais up -d terminal_alice terminal_bob terminal_manel

# Monitorização e consulta dos indicadores
docker compose --profile monitorizacao up -d --build gnmi gnmic-client
docker exec -it gnmic-client sh
# Na shell do cliente, executar ./scripts/todos.sh
```

| Contentor | Hostname | Papel |
|---|---|---|
| `kamailio` | `acme.operador` | registrar + proxy, executa `src/kamailio.py` (UDP 5060) |
| `gnmi` | `gnmi` | servidor gNMI (TCP 57400) |
| `gnmic-client` | `gnmic-client` | [cliente e exemplos de consulta](gnmic-client/README.md) |
| `sems` | `sipnet.sems` | servidor de conferências (UDP 5050) |
| `terminal_*` | `sipnet.<nome>` | terminais Twinkle (alice, bob e leader em acme, manel em outro.operador) |

Testes automáticos sem interface gráfica: ver [tests/README.md](tests/README.md).

## Trello

Board **IGRS26G10**. Cada cartão tem no Trello o link para o que está aqui no GitHub. As User Stories e as checklists
estão em [docs/backlog/product-backlog.md](docs/backlog/product-backlog.md).

| Cartão | Trello | Diagramas | Testes e capturas |
|---|---|---|---|
| #1 Epic | [tQK0JyWS](https://trello.com/c/tQK0JyWS) | [GRL](docs/grl/README.md) | – |
| #2 Setup | [P14SgSvq](https://trello.com/c/P14SgSvq) | [00 arquitetura](docs/uml/img/00-arquitetura.svg) | [ferramentas de teste](tests/README.md) |
| #3 Registo | [aSZ8kwe5](https://trello.com/c/aSZ8kwe5) | [01](docs/uml/img/01-registo-estados.svg), [02](docs/uml/img/02-registo-sequencia.svg) · [DoD](docs/sprint1/03-registo.md) | [T01–T04](tests/README.md#índice) |
| #4 Chamadas | [zKkOXEwJ](https://trello.com/c/zKkOXEwJ) | [03](docs/uml/img/03-chamada-sequencia.svg), [04](docs/uml/img/04-chamadas-rejeitadas-sequencia.svg) · [DoD](docs/sprint1/04-chamadas.md) | [T05–T08](tests/README.md#índice) |
| #5 Sala comum | [sneSuklV](https://trello.com/c/sneSuklV) | [05](docs/uml/img/05-sala-comum-sequencia.svg) | [T16–T17](tests/README.md#índice), [captura T18](tests/captures/T18-sala-comum-media.pcapng) |
| #6 PIN | [g4139gtC](https://trello.com/c/g4139gtC) | [06](docs/uml/img/06-pin-sequencia.svg) (proposta) | [T18](tests/T18-pin.md) |
| #7 GRL | [gIkosMEO](https://trello.com/c/gIkosMEO) | [GRL](docs/grl/README.md) | – |
| #8 Abrir a sala de equipa | [zn7qDZgt](https://trello.com/c/zn7qDZgt) | [07](docs/uml/img/07-sala-equipa-estados.svg), [08](docs/uml/img/08-sala-equipa-abrir-sequencia.svg) (proposta) | [T09–T10](tests/README.md#índice) (faltam as capturas) |
| #9 Pedido ao leader | – | [07](docs/uml/img/07-sala-equipa-estados.svg), [09](docs/uml/img/09-sala-equipa-pedido-sequencia.svg) (proposta) | [T11–T15](tests/README.md#índice) (faltam as capturas) |
| #10 gNMI | [MFlX09Dh](https://trello.com/c/MFlX09Dh) | [10](docs/uml/img/10-kpi-gnmi-sequencia.svg) (proposta) · [gNMI](gnmi/README.md) | [test_gnmi.py](tests/test_gnmi.py), [captura T19](tests/captures/T19-gnmic-get.pcapng) |
| #11 YANG e KPIs | [a2N17PqG](https://trello.com/c/a2N17PqG) | [10](docs/uml/img/10-kpi-gnmi-sequencia.svg) (proposta) · [YANG](docs/yang/README.md) | [test_kpi.py](tests/test_kpi.py), [test_kpi_sip.py](tests/test_kpi_sip.py) |

## Sprints

| Sprint | Datas | Objetivo |
|---|---|---|
| 1 | 26 nov → 6 dez | Registo, chamadas básicas, sala comum, modelo YANG |
| 2 | 7 dez → 20 dez | Sala de equipa, PIN, gNMI, testes finais |

## Regras de trabalho

Ver [CONTRIBUTING.md](CONTRIBUTING.md).
