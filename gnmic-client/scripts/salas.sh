#!/bin/sh
# Comparar as duas salas na mesma consulta.
exec gnmic -a gnmi:57400 --insecure get --type state --encoding json_ietf \
  --prefix /conference-control/kpis \
  --path /conferencias_comuns --path /conferencias_equipa
