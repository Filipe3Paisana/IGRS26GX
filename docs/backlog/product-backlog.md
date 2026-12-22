# Product Backlog – IGRS26G10 · ConferenceControl 2.0

Cartões do Trello e respetivas tarefas (checklist). Usar `[#N]` nas mensagens de commit
e o link do cartão na descrição de cada Pull Request.

Story Points provisórios (a confirmar com o Product Owner).
Sprint 1: #2, #3, #4, #5, #6, #11 · Sprint 2: #7, #8, #9, #10

---

## #1 · Epic: Utilizar ConferenceControl 2.0
https://trello.com/c/tQK0JyWS
- **Como:** colaborador de uma empresa assinante do serviço
- **Quero:** utilizar salas de conferência com diferentes tipos de acesso e controlo
- **Para:** colaborar com a minha equipa em teletrabalho

Agrupa todos os cartões abaixo.

---

## #2 · Setup do projeto · 2 SP · A (Filipe) · Sprint 1
https://trello.com/c/P14SgSvq
- **Como:** equipa de desenvolvimento
- **Quero:** ter as plataformas e o ambiente de desenvolvimento prontos
- **Para:** poder iniciar o Sprint 1 (Definition of Ready)

- [x] Inscrever o grupo no Moodle
- [ ] Criar board IGRS26G10 e convidar Rui.Lopes@iscte-iul.pt
- [x] Criar repositório GitHub e adicionar os colegas  
- [ ] Todos correrem as imagens Docker dos labs 3 e 4
- [x] Colocar o esqueleto do código no GitHub (estrutura, README, CONTRIBUTING, stubs) – PR `feature/setup`
- [x] Encaminhamento em `src/kamailio.py` (cada pedido para o módulo certo) – PR `feature/setup`

## #3 · Registo e deregisto de utilizadores · 3 SP · A (Filipe) · Sprint 1
https://trello.com/c/aSZ8kwe5
- **Como:** utilizador do domínio acme.operador
- **Quero:** registar e desregistar o meu terminal
- **Para:** poder receber chamadas e usar o serviço

- [x] Filtro geral de domínio no `kamailio.py` (403 Forbidden para domínios externos) – PR `feature/registo`
- [x] Rejeitar REGISTER de domínio diferente de acme.operador (403 Forbidden) – PR `feature/registo`
- [x] Registo com sucesso (200 OK) guardando na base de dados – PR `feature/registo`
- [x] Deregisto (Expires: 0) com 200 OK – PR `feature/registo`
- [x] Deregisto de utilizador não registado (404 Not Found) – PR `feature/registo`
- [x] Diagrama de estados – `docs/sprint1/03-registo.md`
- [x] Diagrama de sequência de mensagens – `docs/sprint1/03-registo.md`
- [ ] Teste + captura Wireshark  _(fichas T01–T04 e .pcap no PR; faltam os prints do Twinkle/Wireshark)_

## #4 · Chamadas de voz entre utilizadores · 3 SP · A (Filipe) · Sprint 1
https://trello.com/c/zKkOXEwJ
- **Como:** utilizador do domínio acme.operador
- **Quero:** ligar a outro utilizador acme e terminar a chamada
- **Para:** falar com os meus colegas

- [x] INVITE para utilizador registado é encaminhado – PR `feature/registo`
- [x] Destino não registado responde 404 Not Found (ou 480) – PR `feature/registo` (escolhido 404)
- [x] BYE termina a sessão – PR `feature/registo`
- [x] Diagrama de sequência + Connection State View – `docs/sprint1/04-chamadas.md`
- [ ] Teste + captura Wireshark  _(fichas T05–T08 e .pcap no PR; faltam os prints do Twinkle/Wireshark)_

## #5 · Aceder à sala comum · 3 SP · B · Sprint 1
https://trello.com/c/sneSuklV
- **Como:** utilizador do domínio acme.operador
- **Quero:** entrar e sair da sala comum (sip:common@acme.operador)
- **Para:** reunir com qualquer colega da empresa

- [x] INVITE de utilizador acme encaminhado para o servidor de conferências
- [x] INVITE de domínio externo responde 403 Forbidden (testar o filtro do #3)
- [x] BYE encaminhado para o servidor de conferências
- [x] Diagrama de sequência + Connection State View
- [x] Testes + captura (utilizador acme e utilizador externo)

## #6 · Validar acesso por PIN · 2 SP · B · Sprint 2
https://trello.com/c/g4139gtC
- **Como:** utilizador
- **Quero:** validar o meu acesso enviando o meu PIN
- **Para:** provar que tenho direito a usar o serviço

- [ ] MESSAGE para sip:validar@acme.operador com corpo 0000 responde 200 OK
- [ ] PIN errado responde 403 Forbidden
- [ ] Diagrama de sequência
- [ ] Teste + captura Wireshark

## #7 · Diagrama GRL · 2 SP · A (Filipe) · Sprint 1
https://trello.com/c/gIkosMEO
- **Como:** equipa de desenvolvimento
- **Quero:** representar em GRL os atores, objetivos, tarefas e recursos do serviço
- **Para:** derivar daí o Product Backlog

- [x] Atores: Operador ACME, Empresa cliente, Colaborador, Chefe de equipa – `docs/grl/README.md`
- [x] Objetivos: lucro, +10% tráfego de voz, produtividade, segurança, conciliação vida pessoal/profissional, gestão eficiente de equipas
- [x] Recursos: servidor de conferências, terminal com ligação, assinatura válida
- [x] Relações positivas/negativas (ex.: servidor de conferências reduz lucro; teletrabalho reduz coesão social)
- [ ] Exportar imagem para `docs/grl` e anexar ao cartão  _(imagem em `docs/grl/grl.png`, gerada por `docs/grl/grl.py`; falta anexar ao cartão)_

## #8 · Abrir a sala de equipa · 3 SP · C · Sprint 2
https://trello.com/c/zn7qDZgt
- **Como:** chefe de equipa
- **Quero:** abrir a sala de equipa ao entrar nela
- **Para:** gerir as reuniões da minha equipa

- [ ] INVITE do leader para sip:team@acme.operador vai para o servidor e a sala fica "aberta"
- [ ] Outro utilizador com a sala fechada responde 503 Service Unavailable
- [ ] Utilizador externo responde 403 Forbidden (testar o filtro do #3)
- [ ] BYE vai para o servidor; quando o leader sai, a sala fecha
- [ ] Diagrama de estados da sala (aberta/fechada)
- [ ] Teste + captura Wireshark

## #9 · Pedir acesso à sala de equipa com aprovação do leader · 8 SP · C · Sprint 2
(URL por confirmar)
- **Como:** colaborador
- **Quero:** pedir acesso à sala de equipa e ser aprovado pelo chefe de equipa
- **Para:** participar na reunião da minha equipa

- [ ] PRIMEIRO: testar como o softphone envia DTMF (tem de ser SIP INFO)
  _(verificado ao criar o `terminal_leader`: com `dtmf_transport=info` o Twinkle envia `INFO` com
  `Content-Type: application/dtmf-relay` e corpo `Signal=#` / `Signal=*`; ver `tests/README.md`)_
- [ ] Com a sala aberta, enviar MESSAGE ao leader: "sip:X quer entrar"
- [ ] Guardar o pedido pendente enquanto o leader não responde
- [ ] Leader carrega # e o INVITE é encaminhado para o servidor
- [ ] Leader carrega * e o utilizador recebe 603 Decline
- [ ] Diagrama de sequência + Connection State View
- [ ] Testes + capturas (caso aceite e caso rejeitado)

## #10 · Consultar KPIs via gNMI · 5 SP · D · Sprint 2
https://trello.com/c/MFlX09Dh
- **Como:** operador ACME
- **Quero:** consultar os KPIs através de uma interface gNMI
- **Para:** monitorizar o serviço de forma standard

- [x] Servidor gNMI a expor os KPIs do modelo YANG
- [x] Pedido Get a funcionar
- [x] Teste com gnmic + captura
- [x] Documentar no GitHub

## #11 · Modelo YANG e contadores dos KPIs · 3 SP · D · Sprint 1
https://trello.com/c/a2N17PqG
- **Como:** operador ACME
- **Quero:** ter as métricas do serviço definidas formalmente e guardadas
- **Para:** monitorizar o desempenho do serviço

- [x] Definir lista de KPIs (conferências totais, falhadas, recusadas pelo leader, registos rejeitados...)
- [x] Escrever o ficheiro .yang
- [x] Validar o .yang com pyang
- [x] Contadores em memória (não persistente)
- [x] Contadores guardados em ficheiro/SQLite (persistente)
- [x] Disponibilizar a função `kpi.inc()` aos colegas até 1 dez

---

## Modelo de descrição de Pull Request

```
Cartão Trello: [#N] <título> – <URL do cartão>

## Tarefas concluídas
- [x] <item da checklist feito neste PR>
- [ ] <item que fica para outro PR>

## Como testar
<passos, resultado esperado (código SIP), ficheiro .pcap>
```
