# Cliente gNMI do laboratório

Na raiz do projeto, iniciar os serviços de monitorização e abrir uma shell no cliente.

```sh
docker compose --profile monitorizacao up -d --build gnmi gnmic-client
docker exec -it gnmic-client sh
```

O cliente fica em execução depois de sair da shell aberta com `docker exec`. A partir de `/app`, executar os exemplos individualmente.

```sh
./scripts/todos.sh
./scripts/salas.sh
./scripts/indicador.sh
./scripts/indicador.sh conferencias_falhadas
```

O primeiro exemplo equivale ao seguinte comando dentro do cliente.

```sh
gnmic -a 127.0.0.1:57400 --insecure get \
  --type state \
  --encoding json_ietf \
  --path /conference-control/kpis
```

O cliente e o [servidor](../gnmi/README.md) têm endereços distintos na rede Docker `gnmi-network`. O `socat` encaminha a porta local do cliente para `gnmi:57400`. Os exemplos de consulta por sala e por indicador usam diretamente este endereço. Para observar os pedidos na rede, capturar o tráfego na interface de rede do cliente com o filtro de visualização `tcp.port == 57400` no Wireshark.

O cliente não monta o volume SQLite. A comunicação sem TLS destina-se ao laboratório.
