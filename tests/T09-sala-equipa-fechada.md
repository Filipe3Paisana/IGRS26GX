# T09 – Sala de equipa fechada

**Cartão Trello:** #8 · **Módulo:** `src/sala_equipa.py` (`tratar`)

## Objetivo
Com a sala de equipa fechada (o leader não está lá dentro), um utilizador acme que liga para
`sip:team@acme.operador` é rejeitado.

## Passos
Twinkle por linha de comandos (ver `tests/README.md`). Alice registada; o leader não está na sala.
1. Iniciar a captura `T09-sala-equipa-fechada.pcap`.
2. alice: `call sip:team@acme.operador`
3. Parar a captura.

## Mensagens
| # | De → Para | Mensagem |
|---|---|---|
| F1 | alice → kamailio | `INVITE sip:team@acme.operador` |
| F2 | kamailio → alice | `503 Service Unavailable` |
| F3 | alice → kamailio | `ACK` (o proxy não o reencaminha) |

## Resultado esperado
**503 Service Unavailable** (RFC 3261, 21.5.4): o serviço existe, mas está temporariamente
indisponível. Log do Kamailio: `sala de equipa fechada: 503 para sip:alice@acme.operador`.

## Captura
`captures/T09-sala-equipa-fechada.pcap`
