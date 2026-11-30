# Sala comum sip:common@acme.operador – Responsável: B
# STUB: a implementar.
import KSR as KSR

import config
import encaminhamento
import kpi


def tratar(msg):
    """Pedidos relativos à sala comum (To ou From = sip:common@acme.operador).

    Comportamento esperado:
      - INVITE de utilizador acme -> encaminhar para o servidor de conferências:
        encaminhamento.encaminhar_para_servidor_conf(config.SALA_COMUM)
        p.ex. kpi.inc("conferencias_comum")
      - ACK/BYE do diálogo (To com tag, $tt) -> encaminhamento.pedido_em_dialogo(metodo)
      - utilizador de domínio externo -> 403 Forbidden (já garantido pela
        verificação de domínio em kamailio.py)
      - servidor de conferências não responde -> contar falha,
        p.ex. kpi.inc("conferencias_falhadas")

    TODO (B): implementar. Até lá responde 501 Not Implemented.
    """
    if KSR.pv.get("$rm") != "ACK":      # nunca se responde a um ACK
        KSR.sl.send_reply(501, "Not Implemented")
    return 1
