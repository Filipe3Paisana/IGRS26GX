# Testes

Um ficheiro por cenário (`T01-registo-ok.md`, `T02-registo-dominio-externo.md`, ...), cada um
com objetivo, passos, resultado esperado (código SIP) e a captura em `captures/`.

## Ferramentas

- `sip_teste.py`: cliente SIP mínimo, sem dependências, para testar sem o Twinkle.
- `correr.sh`: corre o `sip_teste.py` num contentor (`nicolaka/netshoot`) ligado à rede `sipnet`.
- `capturar.sh`: corre um ou mais passos (separados por `++`) e grava o tráfego visto pelo
  Kamailio em `captures/<nome>.pcap` (abre-se no Wireshark).

```bash
docker compose up -d kamailio
tests/correr.sh register alice acme.operador 3600 --espera 200
tests/capturar.sh T01-registo-ok register alice acme.operador 3600 --espera 200
```

## Índice

| Teste | Cenário | Esperado | Cartão |
|---|---|---|---|
| [T01](T01-registo-ok.md) | registo acme | 200 | #3 |
| [T02](T02-registo-dominio-externo.md) | registo de domínio externo | 403 | #3 |
| [T03](T03-deregisto-ok.md) | deregisto de registado | 200 | #3 |
| [T04](T04-deregisto-nao-registado.md) | deregisto de não registado | 404 | #3 |
| [T05](T05-chamada-ok.md) | chamada acme → acme registado | 200 | #4 |
| [T06](T06-chamada-destino-nao-registado.md) | chamada para não registado | 404 | #4 |
| [T07](T07-chamada-origem-externa.md) | chamada de domínio externo | 403 | #4 |
| [T08](T08-metodo-nao-suportado.md) | método não suportado | 405 | #4 |
| [T09](T09-sala-equipa-fechada.md) | sala de equipa fechada | 503 | #8 |
| [T10](T10-sala-equipa-abrir-fechar.md) | leader abre e fecha a sala; domínio externo | 200, 403, 503 | #8 |
| [T11](T11-sala-equipa-pedido-aceite.md) | pedido aceite pelo leader (#) | 200 | #9 |
| [T12](T12-sala-equipa-pedido-recusado.md) | pedido recusado pelo leader (*) | 603 | #9 |
| [T13](T13-sala-equipa-sem-resposta.md) | o leader não decide a tempo | 408 | #9 |
| [T14](T14-sala-equipa-pedido-cancelado.md) | quem pediu desiste (CANCEL) | 487 | #9 |
| [T15](T15-sala-equipa-ocupada.md) | segundo pedido enquanto o leader decide | 486 | #9 |
| [T16](T16-sala-comum-ok.md) | entrada e saída da sala comum | 200 ao INVITE e BYE | #5 |
| [T17](T17-sala-comum-dominio-externo.md) | acesso externo à sala comum | 403 | #5 |

## Testar com o Twinkle sem interface gráfica

O Twinkle tem um modo de linha de comandos (`twinkle -c`) que não precisa do XQuartz. Os comandos
(`register`, `call`, `answer`, `auto_answer`, `dtmf`, `message`, `bye`, `quit`, …; ver `help`) são lidos
do stdin. Por exemplo, o bob atende sozinho e o leader liga-lhe, carrega em `#` e desliga:

```bash
T="$PWD/config/twinkle"
# bob: regista-se e atende automaticamente (fica 30 s à espera)
docker run -d --rm --network sipnet --hostname sipnet.bob \
  -v "$T/Bob.cfg:/tmp/twinkle/Bob.cfg:ro" -v "$T/twinkle_bob.sys:/tmp/twinkle/twinkle.sys:ro" \
  -v "$T/.asoundrc:/root/.asoundrc:ro" --entrypoint sh twinkle:igrs_2026 -c \
  'mkdir -p /root/.twinkle && cp -R /tmp/twinkle/* /root/.twinkle/ &&
   (sleep 2; echo register; echo "auto_answer -a on"; sleep 30; echo quit) | /usr/local/bin/twinkle -c'
# leader: regista-se, liga ao bob, envia o DTMF # (vai num SIP INFO) e desliga.
# Numa chamada normal o Kamailio reencaminha o INFO para o bob (200 OK); só no diálogo
# com a sala de equipa (To = sip:team@acme.operador) é que o INFO vai para tratar_dtmf().
docker run --rm --network sipnet --hostname sipnet.leader \
  -v "$T/Leader.cfg:/tmp/twinkle/Leader.cfg:ro" -v "$T/twinkle_leader.sys:/tmp/twinkle/twinkle.sys:ro" \
  -v "$T/.asoundrc:/root/.asoundrc:ro" --entrypoint sh twinkle:igrs_2026 -c \
  'mkdir -p /root/.twinkle && cp -R /tmp/twinkle/* /root/.twinkle/ &&
   (sleep 2; echo register; sleep 2; echo "call sip:bob@acme.operador"; sleep 5; echo "dtmf #"; sleep 3; echo bye; sleep 2; echo quit) |
   /usr/local/bin/twinkle -c'
```

Para gravar o tráfego, usar o `capturar.sh` ou um `tcpdump` com `--network container:kamailio`.

Ao arrancar, o Twinkle envia um `PUBLISH` (presença) e recebe `405 Method Not Allowed`. É esperado:
o serviço não trata presença.
