# T09 – Entrada e saída da sala comum

**Cartão Trello** #5

Um utilizador de `acme.operador` entra em `sip:common@acme.operador` e termina a sessão. Com Kamailio e SEMS em execução:

```bash
tests/capturar.sh T09-sala-comum-ok chamada alice common --sem-registo-destino --espera 200
```

O cliente envia o INVITE com SDP, usa o Contact e o Record-Route da resposta para enviar ACK e BYE, e exige 200 nos dois pedidos com resposta final.

## Sequência observada

```mermaid
sequenceDiagram
    participant A as Alice
    participant K as Kamailio
    participant S as SEMS
    A->>K: INVITE sip:common@acme.operador (SDP)
    K-->>A: 100 Trying
    K->>S: INVITE sip:common@sipnet.sems:5050 (Record-Route)
    S-->>K: 200 OK (Contact e SDP)
    K-->>A: 200 OK (Contact e SDP)
    A->>K: ACK (Route)
    K->>S: ACK
    A->>K: BYE (Route)
    K->>S: BYE
    S-->>K: 200 OK
    K-->>A: 200 OK
```

Todas as mensagens partilham o Call-ID `1da293463069@192.168.16.7` e a tag From `324dc574`. A tag To `677A3F4B-6B172A13000C8665-065776C0` identifica o diálogo confirmado. O intervalo entre os dois 200 OK recebidos pela Alice foi de 10,8 ms.

| Pedido | CSeq | Branch da Alice | Branch do Kamailio | Duração observada no lado da Alice |
|---|---|---|---|---|
| INVITE | 1 | `z9hG4bKec68efeb` | `z9hG4bK0c36.240293656357f0734505c815fa8822b3.0` | 31,0 ms até 200 |
| ACK | 1 | `z9hG4bKb2a14f1d` | `z9hG4bK0c36.4a63e7ca8618505d352f7d4f971a5738.0` | Sem resposta SIP |
| BYE | 2 | `z9hG4bKa6584796` | `z9hG4bKdb36.239f062a7aa01b911f6be1c998ede996.0` | 8,1 ms até 200 |

O SDP negoceia uma ligação RTP direta entre a Alice e o SEMS. Este teste e a captura verificam a sinalização SIP. A audição entre participantes requer um teste de media com dois terminais.

**Resultado** Passou. [Captura SIP](captures/T09-sala-comum-ok.pcap)
