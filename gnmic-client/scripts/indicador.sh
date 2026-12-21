#!/bin/sh
# Indicar o nome da folha como primeiro argumento ou consultar o total.
exec gnmic -a gnmi:57400 --insecure get --type state --encoding json_ietf \
  --path "/conference-control/kpis/${1:-conferencias_totais}"
