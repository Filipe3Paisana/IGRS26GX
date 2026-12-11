# Sala de equipa sip:team@acme.operador – Responsável: C
#
# Comportamento (enunciado, secção 2, e diagramas docs/uml/07 e 08):
#   - o leader (sip:leader@acme.operador) "abre" a sala: o INVITE dele vai para o SEMS
#     e a sala fica aberta quando o SEMS responde 200 OK;
#   - outro utilizador com a sala fechada -> 503 Service Unavailable;
#   - o BYE do leader fecha a sala (o leader é sempre o último a sair).
# Utilizadores de outros domínios já recebem 403 em kamailio.py e nunca chegam aqui.
# Falta (cartão #9): pedido de acesso com a sala aberta e decisão do leader por DTMF.
import KSR as KSR

import config
import encaminhamento
import kpi

# Estado partilhado: o Kamailio corre vários processos (children=4) e cada um tem a sua
# cópia das variáveis Python. Por isso o estado da sala fica em memória partilhada
# ($shv), declarada com shvset em config/kamailio.cfg (como no lab #5).
SHV_SALA_ABERTA = "$shv(sala_equipa_aberta)"   # 0 fechada / 1 aberta

# Nomes das funções que o Kamailio chama mais tarde (métodos da classe em kamailio.py)
CB_RESPOSTA = "ksr_sala_equipa_resposta"     # t_on_reply: respostas do SEMS ao leader
CB_FALHA = "ksr_sala_equipa_falha"           # t_on_failure: o SEMS falhou


def tratar(msg):
    """Pedidos relativos à sala de equipa (To ou From = sip:team@acme.operador)."""
    metodo = KSR.pv.get("$rm")

    # Pedidos dentro de um diálogo já criado (o To tem tag): ACK, BYE, re-INVITE...
    if KSR.pv.get("$tt") is not None:
        if metodo == "BYE" and config.LEADER in (KSR.pv.get("$fU"), KSR.pv.get("$tU")):
            fechar_sala()
        return encaminhamento.pedido_em_dialogo(metodo)

    if metodo == "CANCEL":                     # desistência antes da resposta (RFC 3261, 9.2)
        if KSR.tm.t_check_trans() > 0:
            return encaminhamento.relay()
        KSR.sl.send_reply(481, "Call/Transaction Does Not Exist")
        return 1

    if metodo == "ACK":                        # ACK de uma resposta de erro: o tm absorve-o
        if KSR.tm.t_check_trans() > 0:
            KSR.tm.t_relay()
        return 1

    if metodo != "INVITE":
        KSR.hdr.append_to_reply("Allow: INVITE, ACK, BYE, CANCEL\r\n")
        KSR.sl.send_reply(405, "Method Not Allowed")
        return 1

    if KSR.pv.get("$fU") == config.LEADER:
        return abrir_sala()

    if KSR.pv.geti(SHV_SALA_ABERTA) != 1:
        # 503 (RFC 3261, 21.5.4): o serviço está temporariamente indisponível.
        KSR.info("  sala de equipa fechada: 503 para %s\n" % KSR.pv.get("$fu"))
        KSR.sl.send_reply(503, "Service Unavailable")
        return 1

    # Sala aberta: o pedido ao leader é o cartão #9.
    KSR.sl.send_reply(501, "Not Implemented")
    return 1


def abrir_sala():
    """INVITE do leader: vai para o SEMS. A sala só abre quando chegar o 200 OK
    (função resposta), para não ficar "aberta" se o SEMS falhar."""
    KSR.info("  leader entra na sala de equipa\n")
    KSR.tm.t_on_reply(CB_RESPOSTA)
    KSR.tm.t_on_failure(CB_FALHA)
    return encaminhamento.encaminhar_para_servidor_conf(config.SALA_EQUIPA)


def resposta(msg):
    """Resposta do SEMS ao INVITE do leader (registada com t_on_reply)."""
    if KSR.pv.geti("$rs") == 200 and KSR.pv.get("$rm") == "INVITE":
        if KSR.pv.geti(SHV_SALA_ABERTA) != 1:      # só conta a 1.ª vez (o 200 pode repetir-se)
            KSR.pv.seti(SHV_SALA_ABERTA, 1)
            kpi.inc("conferencias_equipa")
            KSR.info("  sala de equipa ABERTA\n")
    return 1


def fechar_sala():
    KSR.pv.seti(SHV_SALA_ABERTA, 0)
    KSR.info("  leader saiu: sala de equipa FECHADA\n")


def falha(msg):
    """Failure route (t_on_failure): o SEMS não respondeu ou respondeu com erro."""
    if KSR.tm.t_is_canceled() > 0:
        return 1                           # o leader desistiu: o tm responde 487
    kpi.inc("conferencias_falhadas")
    return 1


def tratar_dtmf(msg):
    """SIP INFO do leader com a tecla premida. A implementar no cartão #9."""
    KSR.sl.send_reply(501, "Not Implemented")
    return 1
