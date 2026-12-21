# Consulta de indicadores por gNMI — cartão #10

O [servidor](server.py) implementa a operação `Get` para as nove folhas do [modelo YANG](../docs/yang/conference-control-kpi.yang). Cada pedido lê a tabela `kpis` uma única vez, em modo de leitura apenas. O total resulta da soma das conferências das duas salas. Os contadores auxiliares do Kamailio ficam fora da resposta.

## Arranque no laboratório

Na raiz do projeto, iniciar o serviço com o perfil de monitorização. O Compose pode recriar o Kamailio se a configuração do volume tiver mudado.

```sh
docker compose --profile monitorizacao up -d --build gnmi
```

O Kamailio inicializa a base de dados no volume `kpi-data`. O servidor gNMI monta o mesmo volume em modo de leitura. O endereço publicado no computador é `127.0.0.1:57400`. O serviço de laboratório funciona sem TLS nem autenticação. Manter a porta restrita à máquina local.

## Consultas com o gnmic

Consultar todos os indicadores de estado em JSON_IETF e, em seguida, apenas o total em JSON.

```sh
gnmic -a 127.0.0.1:57400 --insecure get --type state --encoding json_ietf --path /conference-control/kpis
gnmic -a 127.0.0.1:57400 --insecure get --encoding json --path /conference-control/kpis/conferencias_totais
```

Em JSON_IETF os valores `uint64` são cadeias de algarismos decimais. Em JSON são números. Também se pode consultar a raiz `/`, o contentor `/conference-control` ou várias folhas no mesmo pedido com `--prefix` e várias opções `--path`.

Um caminho desconhecido devolve `NotFound`. Se o Kamailio ainda não tiver criado a base de dados, a consulta devolve `Unavailable`. Se faltar um contador obrigatório ou o valor estiver fora do intervalo permitido, devolve `DataLoss`. As operações `Set`, `Subscribe` e `Capabilities` ficam fora desta implementação.

## Testes de integração

Com o executável `gnmic` no PATH e num ambiente virtual Python, executar na raiz do projeto.

```sh
python3 -m pip install -r gnmi/requirements.txt
python3 -m unittest discover -s tests -p test_gnmi.py -v
```

Os [testes](../tests/test_gnmi.py) usam uma base de dados temporária criada por `src/kpi.py` e uma porta local dinâmica. Com o gnmic 0.50.0 passaram os cinco cenários seguintes.

| Cenário | Resultado observado |
|---|---|
| Catálogo em JSON_IETF | Nove folhas com nomes iguais aos do modelo. Duas conferências comuns e três de equipa deram um total de cinco. |
| Atualização sem reinício | O total passou de cinco para seis após um incremento. |
| Prefixo e duas folhas | A consulta devolveu dois e três para as respetivas salas. |
| Contador auxiliar `registos` | `NotFound` |
| Ficheiro SQLite indisponível | `Unavailable`, sem criar um novo ficheiro |

Para executar fora do Docker, definir `KPI_DB_PATH` com o caminho da base de dados existente e executar `python3 gnmi/server.py`. Por omissão, o servidor lê `kpis.db` na pasta de trabalho e escuta em `127.0.0.1:57400`. A variável `GNMI_LISTEN` permite alterar o endereço.
