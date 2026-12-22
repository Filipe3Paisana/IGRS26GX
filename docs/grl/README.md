# GRL · ConferenceControl 2.0

Cartão do Trello: [#7 · Diagrama GRL](https://trello.com/c/gIkosMEO)

![GRL do ConferenceControl 2.0](grl.png)

Versão vetorial: [grl.svg](grl.svg). O diagrama é gerado pelo script [grl.py](grl.py), que tem os elementos e as
ligações em tabelas. Para alterar o diagrama, edita as tabelas e corre:

```bash
python3 docs/grl/grl.py      # escreve grl.svg e, no macOS, grl.png (com o sips)
```

A notação é a do exemplo de GRL do enunciado:

| Símbolo | Significado |
|---|---|
| ator | limite tracejado |
| objetivo | retângulo de cantos redondos |
| softgoal | "nuvem" (qualidade sem critério exato de satisfação) |
| tarefa | hexágono |
| recurso | retângulo |
| decomposição | barra no elemento-pai. **And**: o pai precisa de todos os filhos. **Or**: basta um dos filhos |
| contribuição | seta verde (+ Help, + Some+) ou vermelha (− Hurt) |
| dependência | "D" na linha, com o lado curvo virado para o elemento de que se depende |

## Origem dos elementos

Os elementos vêm das "Notas dos requisitos do serviço" do enunciado. As citações são do enunciado.

| Ator | Elemento | Tipo | Nota do enunciado |
|---|---|---|---|
| Operador ACME | Portfólio de serviços enriquecido | softgoal | "Oferecer este serviço contribui simultaneamente para enriquecer o seu portfólio de serviços" |
| | Tráfego de voz +10% | softgoal | "…e para aumentar em 10% o tráfego de voz transportado" |
| | Lucros do operador | softgoal | "…e, consequentemente, para os lucros do operador" |
| | Servidores de conferências (SEMS) | recurso | "Oferecer o serviço implica a utilização de servidores de conferências com o respetivo impacto negativo nos lucros" |
| | Serviço seguro (obrigatório) | softgoal | "ser seguro é um objetivo obrigatório para o operador e para o assinante" |
| | Controlar o acesso ao serviço | objetivo | "O acesso geral ao serviço pode ser efetuado de duas formas em alternativa" (domínio ou PIN) |
| | Verificar o domínio acme.operador (403) | tarefa | "Impossibilitar o acesso […] a outros utilizadores […] que não pertencentes ao domínio acme.operador contribui de alguma forma para este objetivo" |
| | Validar o PIN por SIP MESSAGE (200 / 403) | tarefa | SIP MESSAGE para sip:validar@acme.operador; PIN 0000 recebe 200, caso contrário outra resposta adequada |
| | Oferecer ConferenceControl 2.0 | objetivo | o serviço em si |
| | Serviços básicos, Sala comum, Sala de equipa | objetivos | registo e chamadas, sip:common, sip:team |
| | Monitorizar o desempenho do serviço (KPIs) | objetivo | KPIs persistentes e não persistentes, lidos por gNMI, modelo YANG |
| Empresa assinante (PME) | Produtividade da empresa | softgoal | "a empresa contribuí para a produtividade da empresa" |
| | Coesão social | softgoal | "…mas tem como efeito secundário uma redução na sua coesão social" |
| | Serviço seguro (obrigatório) | softgoal | objetivo obrigatório "para o operador e para o assinante" |
| | Assinar o ConferenceControl 2.0 | tarefa | a assinatura é o que dá acesso aos colaboradores |
| Colaborador | Produtividade; Compatibilizar vida profissional e pessoal | softgoals | "contribuí para a produtividade destes utilizadores bem como a compatibilização sua vida profissional/pessoal" |
| | Assinatura válida no acme.operador; Terminal com ligação | recursos | "dependente de acesso a um terminal com connecção e uma assinatura válida no operador acme.operador" |
| | Registar o terminal, Fazer chamadas, Entrar na sala comum, Pedir acesso à sala de equipa | tarefas | funcionalidades usadas pelo colaborador |
| Chefe de equipa | Gestão eficiente de equipas | softgoal | "controlar uma sala de conferências, contribuindo assim para a gestão eficiente de equipas" |
| | Controlar a sala de equipa | objetivo | abrir, aceitar/rejeitar pedidos, fechar |
| | AoR especial sip:leader@acme.operador | recurso | "com um AoR especial […] tem acesso a funcionalidades especiais" |

## Relações

| De | Para | Ligação | Porquê |
|---|---|---|---|
| Oferecer ConferenceControl 2.0 | Portfólio enriquecido | + Help | novo serviço suplementar |
| Oferecer ConferenceControl 2.0 | Tráfego de voz +10% | + Help | as conferências geram chamadas de voz |
| Tráfego de voz +10% | Lucros do operador | + Help | mais tráfego, mais receita |
| Servidores de conferências | Lucros do operador | − Hurt | custo dos servidores |
| Controlar o acesso | Serviço seguro (operador) | + Some+ | o enunciado diz que "contribui de alguma forma" |
| Disponibilizar o serviço | Produtividade da empresa | + Help | teletrabalho com reuniões |
| Disponibilizar o serviço | Coesão social | − Hurt | menos contacto presencial |
| Utilizar ConferenceControl 2.0 | Produtividade; Conciliação | + Help | reuniões sem deslocações |
| Controlar a sala de equipa | Gestão eficiente de equipas | + Help | o leader decide quem entra |
| Serviço seguro (empresa) | Serviço seguro (operador) | dependência | a empresa depende do operador para a segurança |
| Assinatura válida (colaborador) | Assinar o serviço (empresa) | dependência | a assinatura é feita pela empresa |
| Pedir acesso à sala de equipa | Aceitar (#) ou rejeitar (*) | dependência | só entra se o leader aceitar |
| Utilizar ConferenceControl 2.0 | Oferecer ConferenceControl 2.0 | dependência | o colaborador depende de o operador oferecer o serviço |
| Abrir a sala (leader) | Sala de equipa sip:team | dependência | a sala é implementada pelo operador |
| Registar/deregistar; Estabelecer sessões | Base de dados de registos | dependência | o proxy procura o contacto no registo |
| Consultar KPIs por gNMI | Modelo YANG dos KPIs | dependência | o gNMI expõe os dados segundo o modelo YANG |

## Do GRL ao Product Backlog

Cada tarefa do Operador ACME corresponde a um cartão do Product Backlog ([product-backlog.md](../backlog/product-backlog.md)):

| Tarefa / objetivo no GRL | Cartão |
|---|---|
| Registar e deregistar utilizadores; Rejeitar registos de outros domínios | #3 |
| Estabelecer e terminar sessões de voz | #4 |
| Sala comum: encaminhar INVITE e BYE para o SEMS | #5 |
| Validar o PIN por SIP MESSAGE | #6 |
| O leader abre e fecha a sala; Sala fechada: 503 | #8 |
| Avisar o leader (SIP MESSAGE); Decisão por DTMF | #9 |
| Contar KPIs; Consultar KPIs por gNMI; Modelo YANG | #10, #11 |
| Ambiente (Kamailio, SEMS, terminais) | #2 |
