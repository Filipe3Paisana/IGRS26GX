# T10 – O leader abre e fecha a sala de equipa

**Cartão Trello:** #8 · **Módulo:** `src/sala_equipa.py` (`abrir_sala`, `resposta`, `fechar_sala`)

## Objetivo
O INVITE do leader vai para o SEMS e a sala abre quando o SEMS responde 200 OK. Um utilizador de
outro domínio não entra. O BYE do leader fecha a sala e, a partir daí, os outros recebem 503.

## Passos
Twinkle por linha de comandos: leader e alice registados; manel aberto (não se regista).
1. Iniciar a captura `T10-sala-equipa-abrir-fechar.pcap`.
2. leader: `call sip:team@acme.operador` (o SEMS atende)
3. manel: `call sip:team@acme.operador`
4. Esperar uns segundos (áudio leader ↔ SEMS) e depois leader: `bye`
5. alice: `call sip:team@acme.operador`
6. Parar a captura.

## Mensagens
| # | De → Para | Mensagem |
|---|---|---|
| F1 | leader → kamailio | `INVITE sip:team@acme.operador` (SDP) |
| F2 | kamailio → leader | `100 Trying` |
| F3 | kamailio → sems | `INVITE sip:team@sipnet.sems:5050` |
| F4 | sems → kamailio | `200 OK` (SDP do SEMS): a sala abre |
| F5 | kamailio → leader | `200 OK` |
| F6 | leader → kamailio → sems | `ACK` |
| – | leader ↔ sems | RTP |
| F7 | manel → kamailio | `INVITE sip:team@acme.operador` · From `<sip:manel@outro.operador>` |
| F8 | kamailio → manel | `403 Forbidden` |
| F9 | manel → kamailio | `ACK` |
| F10 | leader → kamailio → sems | `BYE`: a sala fecha |
| F11 | sems → kamailio → leader | `200 OK` |
| F12 | alice → kamailio | `INVITE sip:team@acme.operador` |
| F13 | kamailio → alice | `503 Service Unavailable` |
| F14 | alice → kamailio | `ACK` |

## Resultado esperado
200 OK ao leader, 403 ao manel (filtro de domínio em `kamailio.py`) e 503 à alice depois de a sala
fechar. Logs do Kamailio: `sala de equipa ABERTA` (só depois do 200 OK do SEMS) e
`leader saiu: sala de equipa FECHADA`. KPI `conferencias_equipa` +1.

## Captura
`captures/T10-sala-equipa-abrir-fechar.pcap`
