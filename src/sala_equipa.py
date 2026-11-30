# Sala de equipa sip:team@acme.operador – Responsável: C
# STUB: a implementar.
import KSR as KSR

import config
import encaminhamento
import kpi

# ATENÇÃO – estado partilhado: NÃO guardar o estado da sala em variáveis Python
# globais. O Kamailio corre vários processos (children=4) e cada um tem a sua
# cópia, por isso o INVITE do leader e o INVITE de outro utilizador podem "ver"
# valores diferentes. Usar memória partilhada ($shv), como no lab #5:
SHV_SALA_ABERTA = "$shv(sala_equipa_aberta)"   # 0 fechada / 1 aberta (iniciada em kamailio.cfg)
#   KSR.pv.seti(SHV_SALA_ABERTA, 1)             abrir a sala
#   KSR.pv.geti(SHV_SALA_ABERTA) == 1           a sala está aberta?
# O pedido pendente (quem quer entrar + transação suspensa) também tem de ficar em
# memória partilhada: mais variáveis $shv declaradas em kamailio.cfg ou, para vários
# pedidos ao mesmo tempo, o módulo htable (dicionário partilhado). Pedir ao A.


def tratar(msg):
    """Pedidos relativos à sala de equipa (To ou From = sip:team@acme.operador).

    Comportamento esperado:
      - INVITE do leader (sip:<config.LEADER>@acme.operador) -> encaminhar para o
        servidor de conferências com
        encaminhamento.encaminhar_para_servidor_conf(config.SALA_EQUIPA);
        a sala fica "aberta"
      - ACK/BYE do diálogo (To com tag, $tt) -> encaminhamento.pedido_em_dialogo(metodo)
      - INVITE de outro utilizador acme:
          * sala fechada -> 503 Service Unavailable
          * sala aberta  -> suspender a transação e enviar SIP MESSAGE ao leader:
            "<AoR> pretende aceder à sala da equipa"; esperar pela resposta DTMF
      - BYE -> servidor de conferências; o BYE do leader fecha a sala
        (o leader é sempre o último a sair)
      - domínio externo -> 403 Forbidden (já garantido em kamailio.py)

    TODO (C): implementar. Até lá responde 501 Not Implemented.
    """
    if KSR.pv.get("$rm") != "ACK":      # nunca se responde a um ACK
        KSR.sl.send_reply(501, "Not Implemented")
    return 1


def tratar_dtmf(msg):
    """SIP INFO enviado pelo leader com a tecla premida.

    kamailio.py só chama esta função para um INFO do leader DENTRO do diálogo com a
    sala de equipa (From = leader, To = sip:team@acme.operador). O Twinkle do leader
    (config/twinkle/Leader.cfg, dtmf_transport=info) envia, verificado com o
    terminal_leader:
        Content-Type: application/dtmf-relay
        corpo ($rb): "Signal=#\\r\\nDuration=100"   (ou "Signal=*")

    Comportamento esperado:
      - '#' -> aceita: o INVITE pendente segue para o servidor de conferências
      - '*' -> rejeita: o utilizador recebe 603 Decline, p.ex. kpi.inc("pedidos_recusados_leader")
      - responder 200 OK ao INFO

    TODO (C): implementar. Até lá responde 501 Not Implemented.
    """
    KSR.sl.send_reply(501, "Not Implemented")
    return 1
