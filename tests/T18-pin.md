# T18 – Acesso externo por PIN (cartão #6)

No Twinkle, enviar uma mensagem de texto com `0000` para
`sip:validar@acme.operador`. Após o 200 OK, iniciar a chamada para a sala.
O Kamailio guarda a autorização por utilizador e domínio do From durante
uma hora em memória partilhada. Reiniciar o proxy apaga as autorizações.
O PIN comum e a identidade declarada no From destinam-se apenas ao laboratório.
O Contact do SEMS fica associado ao diálogo até ao BYE ou durante 24 horas
para permitir terminar chamadas mesmo após expirar o PIN.

Com o SEMS ativo e as salas livres, executar na raiz do projeto:

```sh
docker compose run --rm --no-deps -T -e KPI_DB_PATH=/tmp/test-pin.db -v "$PWD/tests:/tmp/tests:ro" --entrypoint sh kamailio -c 'kamailio -DD -E > /tmp/log 2>&1 & sleep 2; cd /tmp/tests; SIP_PROXY=$(hostname -i | cut -d" " -f1) python3 pin_sip.py; status=$?; tail -6 /tmp/log; exit $status'
```

Resultado observado com Kamailio 6.0.3 e SEMS em Docker:

- Sem validação, ambas as salas devolveram 403. PIN errado e URI de validação
  de outro domínio também devolveram 403.
- Com PIN correto, Manel recebeu 200, entrou e saiu da sala comum (200).
  O registo e a chamada para Alice continuaram a receber 403.
- Um segundo AoR externo não herdou a autorização. Mesmo após validar o PIN,
  leader@outro.operador recebeu 503 na sala fechada.
- O líder local abriu a sala sem PIN, recebeu o AoR de Manel e recusou
  com * (603). No pedido seguinte aceitou com # (200). Ambos terminaram
  com BYE (200), o líder em último lugar.

Sem captura de tráfego. A expiração temporal não foi ensaiada.
