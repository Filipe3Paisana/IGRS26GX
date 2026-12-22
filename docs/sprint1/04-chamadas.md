# Cartão #4 · Chamadas de voz: Definition of Done

**Cartão Trello:** [#4](https://trello.com/c/zKkOXEwJ) · **Código:** `src/registo.py` (`chamada_basica`),
`src/encaminhamento.py` (`pedido_em_dialogo`, `relay`) · **Testes:** T05–T08

## Chamada estabelecida e terminada (T05): sequência e Connection State View

![Diagrama de sequência e Connection State View da chamada](../uml/img/03-chamada-sequencia.svg)

Fonte UML: [03-chamada-sequencia.puml](../uml/03-chamada-sequencia.puml). Como no exemplo do enunciado, à esquerda estão as barras
das **transações** (vermelho, com o branch de cada salto) e do **diálogo** (azul, com Call-ID, From tag e To tag): o comprimento
de cada barra é a duração. À direita, junto à mensagem em que o estado muda, está a caixa da **Connection State View**.

Pré-condição: o bob está registado. A captura começa com o REGISTER/200 do bob, que não aparece no diagrama.

### Diálogo

| Diálogo #1 | |
|---|---|
| Call-ID | `f557a3c68361@172.24.0.3` |
| From tag (alice) | `ac44fc5a` |
| To tag (bob) | `b3f8e286` |
| Criado (*early*) | F4/F5: o 180 Ringing já traz a tag do To (RFC 3261, 12.1) |
| Confirmado | F6/F7: 200 OK ao INVITE (12.1, 13.2.2.4) |
| Terminado | F10–F13: BYE e o seu 200 OK (15) |

Como o proxy fez `record_route()` no INVITE (F3 leva `Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>`),
os pedidos seguintes do diálogo (F8 ACK e F10 BYE) trazem `Route: <sip:172.24.0.2;lr;...>`. O proxy consome
esse Route com `loose_route()` e reencaminha (RFC 3261, 12.2.1.1 e 16.12).

### Transações

O Kamailio é um proxy **com estado** (módulo `tm`). Por isso cada transação tem dois lados: uma transação servidor
com a alice e uma transação cliente com o bob. Cada lado tem o seu branch, porque o proxy acrescenta o seu próprio
Via (RFC 3261, 16.6, passo 8).

| Transação | Mensagens | branch alice ↔ proxy | branch proxy ↔ bob |
|---|---|---|---|
| #1 INVITE | F1–F7 | `z9hG4bK628a1020` | `z9hG4bKb867.fa61d61ef11490d7ec8cb5f52fab8e24.0` |
| #2 ACK (ao 200) | F8–F9 | `z9hG4bK30bfdb9a` | `z9hG4bKb867.95ea4e66974946c8e05a9aa11abe599e.0` |
| #3 BYE | F10–F13 | `z9hG4bKa9f64d86` | `z9hG4bK8867.a129de3d5fe58a884076686f1ff1d73e.0` |

O ACK a um **200 OK** é uma transação nova, com branch novo (RFC 3261, 8.1.1.7 e 13.2.2.4). O ACK a uma
resposta de **erro** (ver T06) usa o mesmo branch do INVITE e faz parte da mesma transação (17.1.1.3).

### Connection State View

| Momento | Estado da ligação de média alice ↔ bob | Porquê |
|---|---|---|
| F1/F3 | a estabelecer (linha tracejada: alice ┄●┄ bob) | o INVITE leva a oferta SDP da alice (`c=IN IP4 172.24.0.3`, `m=audio 8000 RTP/AVP 0`, PCMU) |
| F6/F7 + F8/F9 | ativa (linha cheia: alice ━●━ bob) | o 200 OK leva a resposta SDP. Com o ACK, o RTP passa a ir **diretamente** entre os terminais |
| F10–F13 | terminada (sem linha, nomes a cinzento) | o BYE termina a sessão e a média |

O ponto (●) representa o serviço (Kamailio), por onde passa a sinalização. O Kamailio só trata a sinalização: o RTP vai
para os endereços que estão no SDP e **não passa pelo proxy**.

**Limitações da captura com o cliente de teste:**
- O cliente de teste (`tests/sip_teste.py`) não envia RTP e responde com um SDP fixo, igual ao da oferta. Com o
  Twinkle, cada terminal anuncia o seu próprio IP e porta, e o RTP aparece no Wireshark entre os dois terminais.
- No `.pcap`, o ACK reencaminhado (F9) aparece **depois** do BYE (F11). O cliente envia o ACK e o BYE quase ao
  mesmo tempo e o Kamailio trata-os em processos diferentes (`children=4`). A ordem lógica é a do diagrama.

### Mensagens (captura real `tests/captures/T05-chamada-ok.pcap`)

```
F1: INVITE sip:bob@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK628a1020;rport
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:alice@172.24.0.3:5070>
         <SDP: m=audio 8000 RTP/AVP 0>
F2: SIP/2.0 100 trying -- your call is important to us      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK628a1020;rport=5070;received=172.24.0.3
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
F3: INVITE sip:bob@172.24.0.3:5072 SIP/2.0      (172.24.0.2:5060 → 172.24.0.3:5072)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bKb867.fa61d61ef11490d7ec8cb5f52fab8e24.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK628a1020;rport=5070
     Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:alice@172.24.0.3:5070>
         <SDP: m=audio 8000 RTP/AVP 0>
F4: SIP/2.0 180 Ringing      (172.24.0.3:5072 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bKb867.fa61d61ef11490d7ec8cb5f52fab8e24.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK628a1020;rport=5070
     Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:bob@172.24.0.3:5072>
F5: SIP/2.0 180 Ringing      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK628a1020;rport=5070
     Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:bob@172.24.0.3:5072>
F6: SIP/2.0 200 OK      (172.24.0.3:5072 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bKb867.fa61d61ef11490d7ec8cb5f52fab8e24.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK628a1020;rport=5070
     Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:bob@172.24.0.3:5072>
         <SDP: m=audio 8000 RTP/AVP 0>
F7: SIP/2.0 200 OK      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK628a1020;rport=5070
     Record-Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:bob@172.24.0.3:5072>
         <SDP: m=audio 8000 RTP/AVP 0>
F8: ACK sip:bob@172.24.0.3:5072 SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK30bfdb9a;rport
     Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 ACK
     Contact: <sip:alice@172.24.0.3:5070>
F9: ACK sip:bob@172.24.0.3:5072 SIP/2.0      (172.24.0.2:5060 → 172.24.0.3:5072)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bKb867.95ea4e66974946c8e05a9aa11abe599e.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bK30bfdb9a;rport=5070
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 1 ACK
     Contact: <sip:alice@172.24.0.3:5070>
F10: BYE sip:bob@172.24.0.3:5072 SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bKa9f64d86;rport
     Route: <sip:172.24.0.2;lr;ftag=ac44fc5a>
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 2 BYE
     Contact: <sip:alice@172.24.0.3:5070>
F11: BYE sip:bob@172.24.0.3:5072 SIP/2.0      (172.24.0.2:5060 → 172.24.0.3:5072)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bK8867.a129de3d5fe58a884076686f1ff1d73e.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bKa9f64d86;rport=5070
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 2 BYE
     Contact: <sip:alice@172.24.0.3:5070>
F12: SIP/2.0 200 OK      (172.24.0.3:5072 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.2;branch=z9hG4bK8867.a129de3d5fe58a884076686f1ff1d73e.0
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bKa9f64d86;rport=5070
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 2 BYE
     Contact: <sip:bob@172.24.0.3:5072>
F13: SIP/2.0 200 OK      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;received=172.24.0.3;branch=z9hG4bKa9f64d86;rport=5070
     From: <sip:alice@acme.operador>;tag=ac44fc5a
     To: <sip:bob@acme.operador>;tag=b3f8e286
     Call-ID: f557a3c68361@172.24.0.3
     CSeq: 2 BYE
     Contact: <sip:bob@172.24.0.3:5072>
```

## Chamadas rejeitadas (T06–T08)

![Diagrama de sequência das chamadas rejeitadas](../uml/img/04-chamadas-rejeitadas-sequencia.svg)

Fonte UML: [04-chamadas-rejeitadas-sequencia.puml](../uml/04-chamadas-rejeitadas-sequencia.puml). F1–F8 correspondem às capturas. O caso do CANCEL (F9 em diante) está implementado mas ainda não tem teste.

| Teste | Situação | Resposta | Onde no código | RFC 3261 |
|---|---|---|---|---|
| T06 | destino `zeca` não registado | 404 Not Found | `chamada_basica`, `lookup()` falha | 21.4.5 |
| T07 | origem `manel@outro.operador` | 403 Forbidden | `kamailio.py`, verificação de domínio pelo From | 21.4.4 |
| T08 | método `OPTIONS` não suportado | 405 Method Not Allowed + `Allow` | `chamada_basica` | 21.4.6 (o Allow é obrigatório) |

Nenhum destes casos cria um diálogo, porque só há respostas finais de erro (RFC 3261, 12.1). Nos INVITE (T06 e T07),
o ACK usa o **mesmo branch** do INVITE, porque faz parte da transação INVITE (17.1.1.3). O proxy não responde a esse
ACK: um ACK nunca tem resposta.

O caso do CANCEL é diferente: o 180 Ringing do bob já traz a tag do To e cria um diálogo *early* (12.1), que o
487 Request Terminated termina (12.3).

### Mensagens (capturas reais)

Capturas: `tests/captures/T06-chamada-destino-nao-registado.pcap`, `T07-chamada-origem-externa.pcap`,
`T08-metodo-nao-suportado.pcap`.

```
F1: INVITE sip:zeca@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK06be7447;rport
     From: <sip:alice@acme.operador>;tag=2dc26ec0
     To: <sip:zeca@acme.operador>
     Call-ID: 67dd305fe4ee@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:alice@172.24.0.3:5070>
         <SDP: m=audio 8000 RTP/AVP 0>
F2: SIP/2.0 404 Not Found      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK06be7447;rport=5070;received=172.24.0.3
     From: <sip:alice@acme.operador>;tag=2dc26ec0
     To: <sip:zeca@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.9b1b2d22
     Call-ID: 67dd305fe4ee@172.24.0.3
     CSeq: 1 INVITE
F3: ACK sip:zeca@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK06be7447;rport
     From: <sip:alice@acme.operador>;tag=2dc26ec0
     To: <sip:zeca@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.9b1b2d22
     Call-ID: 67dd305fe4ee@172.24.0.3
     CSeq: 1 ACK
     Contact: <sip:alice@172.24.0.3:5070>
F4: INVITE sip:bob@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK7a77cdaa;rport
     From: <sip:manel@outro.operador>;tag=6e85552d
     To: <sip:bob@acme.operador>
     Call-ID: cfc852594325@172.24.0.3
     CSeq: 1 INVITE
     Contact: <sip:manel@172.24.0.3:5070>
F5: SIP/2.0 403 Forbidden      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK7a77cdaa;rport=5070;received=172.24.0.3
     From: <sip:manel@outro.operador>;tag=6e85552d
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.9811ea4a
     Call-ID: cfc852594325@172.24.0.3
     CSeq: 1 INVITE
F6: ACK sip:bob@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK7a77cdaa;rport
     From: <sip:manel@outro.operador>;tag=6e85552d
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.9811ea4a
     Call-ID: cfc852594325@172.24.0.3
     CSeq: 1 ACK
     Contact: <sip:manel@172.24.0.3:5070>
F7: OPTIONS sip:bob@acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK10acaa25;rport
     From: <sip:alice@acme.operador>;tag=c61d7ada
     To: <sip:bob@acme.operador>
     Call-ID: 3292953408f6@172.24.0.3
     CSeq: 1 OPTIONS
     Contact: <sip:alice@172.24.0.3:5070>
F8: SIP/2.0 405 Method Not Allowed      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK10acaa25;rport=5070;received=172.24.0.3
     From: <sip:alice@acme.operador>;tag=c61d7ada
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.e3c08c67
     Call-ID: 3292953408f6@172.24.0.3
     CSeq: 1 OPTIONS
     Allow: INVITE, ACK, BYE, CANCEL, REGISTER, MESSAGE, INFO
```
