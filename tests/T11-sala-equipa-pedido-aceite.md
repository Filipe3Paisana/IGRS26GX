# T11 – Pedido de acesso aceite pelo leader (#)

**Cartão Trello:** #9 · **Módulo:** `src/sala_equipa.py` (`pedir_autorizacao`, `tratar_dtmf`, `continuar`)

## Objetivo
Com a sala aberta, o INVITE da alice fica suspenso e o leader recebe uma SIP MESSAGE. O leader
carrega em `#` e a alice entra na conferência.

## Passos
Twinkle por linha de comandos: leader e alice registados.
1. Iniciar a captura `T11-sala-equipa-pedido-aceite.pcap`.
2. leader: `call sip:team@acme.operador` (abre a sala)
3. alice: `call sip:team@acme.operador` (fica em `100 trying`)
4. No leader aparece `Received message` com o texto
   `sip:alice@acme.operador pretende aceder à sala da equipa. Tecla # aceita, tecla * rejeita.`
5. leader: `dtmf #` (a alice entra)
6. Esperar uns segundos; alice: `bye`; leader: `bye`
7. Parar a captura.

## Mensagens
Depois da abertura da sala (como no T10, F1 a F6):

| # | De → Para | Mensagem |
|---|---|---|
| F1 | alice → kamailio | `INVITE sip:team@acme.operador` (SDP) |
| F2 | kamailio → alice | `100 Trying` (enviado pelo `t_suspend`) |
| F3 | kamailio → leader | `MESSAGE sip:leader@<IP>:5110` · From `<sip:team@acme.operador>` |
| F4 | leader → kamailio | `200 OK` (MESSAGE) |
| F5 | leader → kamailio | `INFO` · `application/dtmf-relay` · `Signal=#` |
| F6 | kamailio → leader | `200 OK` (INFO) |
| F7 | kamailio → sems | `INVITE sip:team@sipnet.sems:5050` (retomado com `t_continue`) |
| F8 | sems → kamailio | `200 OK` (SDP do SEMS) |
| F9 | kamailio → alice | `200 OK` |
| F10 | alice → kamailio → sems | `ACK` |
| – | alice ↔ sems | RTP (o SEMS mistura o áudio da alice e do leader) |

## Resultado esperado
A alice recebe **200 OK** e fica na conferência com o leader. Logs do Kamailio:
`sip:alice@acme.operador pede para entrar: INVITE suspenso, MESSAGE ao leader`,
`leader carregou em # para sip:alice@acme.operador` e `pedido de sip:alice@acme.operador ACEITE pelo leader`.
KPI `pedidos_aceites_leader` +1.

## Captura
`captures/T11-sala-equipa-pedido-aceite.pcap`
