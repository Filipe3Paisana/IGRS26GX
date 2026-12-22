#!/bin/sh
# Consultar todos os indicadores de estado através do encaminhamento local.
exec gnmic -a 127.0.0.1:57400 --insecure get \
  --type state \
  --encoding json_ietf \
  --path /conference-control/kpis
