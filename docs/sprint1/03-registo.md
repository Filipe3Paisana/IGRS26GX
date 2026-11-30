# Cartão #3 · Registo e deregisto: Definition of Done

**Cartão Trello:** [#3](https://trello.com/c/aSZ8kwe5) · **Código:** `src/kamailio.py` (filtro de domínio),
`src/registo.py` (`tratar`, `obter_expires`, `esta_registado`) · **Testes:** T01–T04

## Diagrama de estados

Estado de cada AoR `sip:<user>@acme.operador` na tabela usrloc `location` do registrar.

![Diagrama de estados do registo](../uml/img/01-registo-estados.svg)

Fonte UML: [01-registo-estados.puml](../uml/01-registo-estados.puml)

| Estado | Evento [condição] | Resposta | Próximo estado | Onde no código | Teste |
|---|---|---|---|---|---|
| Not_Registered | REGISTER [To ≠ \*@acme.operador] | 403 Forbidden | Not_Registered | `kamailio.py`, verificação de domínio | T02 |
| Not_Registered | REGISTER [expires = 0] | 404 Not Found | Not_Registered | `registo.tratar`, `esta_registado()` = falso | T04 |
| Not_Registered | REGISTER [expires > 0] | 200 OK | Registered | `registo.tratar`, `KSR.registrar.save()` | T01 |
| Registered | REGISTER [expires > 0] | 200 OK | Registered (renovação) | `KSR.registrar.save()` | – |
| Registered | REGISTER [expires = 0] | 200 OK | Not_Registered | `KSR.registrar.save()` apaga o Contact | T03 |
| Registered | o tempo `expires` termina | – | Not_Registered | o usrloc remove o contacto expirado | – |

Justificação dos códigos (RFC 3261):
- **403 Forbidden (21.4.4):** o servidor percebeu o pedido mas não o vai satisfazer, e autenticar-se não muda nada (ao contrário de 401/407).
- **404 Not Found (21.4.5):** o servidor tem informação definitiva de que o utilizador não existe. Aqui quer dizer que o AoR não tem registos e por isso não há nada para remover.
- **expires (10.2.1.1):** o parâmetro `;expires` do Contact tem prioridade sobre o cabeçalho `Expires`. `Contact: *` só é válido com `Expires: 0` (deregisto total, 10.2.2).

## Diagrama de sequência de mensagens

![Diagrama de sequência do registo](../uml/img/02-registo-sequencia.svg)

Fonte UML: [02-registo-sequencia.puml](../uml/02-registo-sequencia.puml). A numeração F1–F12 é a mesma da lista de mensagens abaixo.

- **Sem diálogos.** Um REGISTER não cria um diálogo (RFC 3261, 10.2). Cada par pedido/resposta é **uma transação**, identificada pelo `branch` do Via (que começa pelo *magic cookie* `z9hG4bK`, 8.1.1.7). A resposta tem o mesmo branch do pedido.
- **To tag.** O registrar acrescenta uma tag ao To na resposta. No 200 OK do registo devolve os contactos atuais com o tempo de validade (10.3, passo 8). No 200 OK do deregisto já não há Contact, porque não sobra nenhum registo.
- **Call-ID.** O cliente de teste usa um Call-ID novo em cada REGISTER. Um terminal real (o Twinkle) reutiliza o mesmo Call-ID e incrementa o CSeq nos registos seguintes para o mesmo registrar (10.2). Para o registrar o resultado é o mesmo.

### Mensagens (capturas reais)

Capturas: `tests/captures/T01-registo-ok.pcap`, `T02-registo-dominio-externo.pcap`, `T03-deregisto-ok.pcap`,
`T04-deregisto-nao-registado.pcap`.

```
F1: REGISTER sip:acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK05e1ab85;rport
     From: <sip:alice@acme.operador>;tag=64d54539
     To: <sip:alice@acme.operador>
     Call-ID: 349543fb882c@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:alice@172.24.0.3:5070>;expires=3600
F2: SIP/2.0 200 OK      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK05e1ab85;rport=5070;received=172.24.0.3
     From: <sip:alice@acme.operador>;tag=64d54539
     To: <sip:alice@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.07c15df2
     Call-ID: 349543fb882c@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:alice@172.24.0.3:5070>;expires=3600
F3: REGISTER sip:outro.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK2e35fc36;rport
     From: <sip:manel@outro.operador>;tag=ba4f365f
     To: <sip:manel@outro.operador>
     Call-ID: 4b38b7e8514a@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:manel@172.24.0.3:5070>;expires=3600
F4: SIP/2.0 403 Forbidden      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK2e35fc36;rport=5070;received=172.24.0.3
     From: <sip:manel@outro.operador>;tag=ba4f365f
     To: <sip:manel@outro.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.59bc2c0f
     Call-ID: 4b38b7e8514a@172.24.0.3
     CSeq: 1 REGISTER
F5: REGISTER sip:acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK03585e94;rport
     From: <sip:bob@acme.operador>;tag=0c4f00ac
     To: <sip:bob@acme.operador>
     Call-ID: 2075473561a8@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:bob@172.24.0.3:5070>;expires=3600
F6: SIP/2.0 200 OK      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK03585e94;rport=5070;received=172.24.0.3
     From: <sip:bob@acme.operador>;tag=0c4f00ac
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.61679b69
     Call-ID: 2075473561a8@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:bob@172.24.0.3:5070>;expires=3600
F7: REGISTER sip:acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bKabd27737;rport
     From: <sip:bob@acme.operador>;tag=5415b158
     To: <sip:bob@acme.operador>
     Call-ID: 464ddf13edd5@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:bob@172.24.0.3:5070>;expires=0
F8: SIP/2.0 200 OK      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bKabd27737;rport=5070;received=172.24.0.3
     From: <sip:bob@acme.operador>;tag=5415b158
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.e1ceb4c1
     Call-ID: 464ddf13edd5@172.24.0.3
     CSeq: 1 REGISTER
F9: REGISTER sip:acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK0552d4bd;rport
     From: <sip:carlos@acme.operador>;tag=3fde9bd8
     To: <sip:carlos@acme.operador>
     Call-ID: 81e97a75e0e9@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:carlos@172.24.0.3:5070>;expires=0
F10: SIP/2.0 404 Not Found      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK0552d4bd;rport=5070;received=172.24.0.3
     From: <sip:carlos@acme.operador>;tag=3fde9bd8
     To: <sip:carlos@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.b3715019
     Call-ID: 81e97a75e0e9@172.24.0.3
     CSeq: 1 REGISTER
F11: REGISTER sip:acme.operador SIP/2.0      (172.24.0.3:5070 → 172.24.0.2:5060)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK7efdf794;rport
     From: <sip:bob@acme.operador>;tag=0949f0b3
     To: <sip:bob@acme.operador>
     Call-ID: 9405dbbc3dcf@172.24.0.3
     CSeq: 1 REGISTER
     Contact: <sip:bob@172.24.0.3:5070>;expires=0
F12: SIP/2.0 404 Not Found      (172.24.0.2:5060 → 172.24.0.3:5070)
     Via: SIP/2.0/UDP 172.24.0.3:5070;branch=z9hG4bK7efdf794;rport=5070;received=172.24.0.3
     From: <sip:bob@acme.operador>;tag=0949f0b3
     To: <sip:bob@acme.operador>;tag=7812c550caae4cb1fb5ef096cce632c0.4d84154e
     Call-ID: 9405dbbc3dcf@172.24.0.3
     CSeq: 1 REGISTER
```
