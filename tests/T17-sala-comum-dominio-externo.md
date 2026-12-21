# T17 – Acesso à sala comum por domínio externo

**Cartão Trello** #5

`manel@outro.operador` tenta entrar em `sip:common@acme.operador`. Com Kamailio e SEMS em execução:

```bash
tests/capturar.sh T17-sala-comum-dominio-externo pedido INVITE manel outro.operador sip:common@acme.operador --espera 403
```

O Kamailio devolveu `403 Forbidden` em 0,8 ms. A captura contém o INVITE, a resposta e o ACK do cliente. O ACK reutiliza o branch `z9hG4bK32f363d7` do INVITE e o Call-ID `09f4a92dcbfa@192.168.16.7`. A resposta e o ACK usam a tag From `5b40f02b` e a tag To `94998d8bec015bf2906ef04ad60e83ba.357e8f9d`. O pedido terminou no Kamailio sem criar um diálogo nem gerar tráfego para o SEMS.

**Resultado** Passou. [Captura SIP](captures/T17-sala-comum-dominio-externo.pcap)
