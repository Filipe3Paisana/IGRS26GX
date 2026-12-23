# Sala de equipa sip:team@acme.operador – Responsável: C
#
# Comportamento (enunciado, secção 2, e diagramas docs/uml/07, 08 e 09):
#   - o leader (sip:leader@acme.operador) "abre" a sala: o INVITE dele vai para o SEMS
#     e a sala fica aberta quando o SEMS responde 200 OK;
#   - outro utilizador com a sala fechada -> 503 Service Unavailable;
#   - outro utilizador com a sala aberta -> o INVITE fica suspenso (t_suspend) e o
#     leader recebe uma SIP MESSAGE; o leader responde com o teclado:
#       # (SIP INFO "Signal=#") -> o INVITE segue para o SEMS
#       * (SIP INFO "Signal=*") -> o utilizador recebe 603 Decline
#   - o BYE do leader fecha a sala (o leader é sempre o último a sair).
# Utilizadores externos com PIN são sempre participantes.
import KSR as KSR

import config
import encaminhamento
import kpi

# ---------------------------------------------------------------------------
# Estado partilhado
# ---------------------------------------------------------------------------
# O Kamailio corre vários processos (children=4) e cada um tem a sua cópia das
# variáveis Python. Por isso o estado fica em memória partilhada ($shv), declarada
# com shvset em config/kamailio.cfg (como no lab #5).
SHV_SALA_ABERTA = "$shv(sala_equipa_aberta)"   # 0 fechada / 1 aberta
SHV_PEDIDO_ATIVO = "$shv(pedido_ativo)"        # 1 = há um INVITE à espera do leader
SHV_PEDIDO_INDEX = "$shv(pedido_index)"        # índice e label identificam a transação
SHV_PEDIDO_LABEL = "$shv(pedido_label)"        #   suspensa (usados pelo t_continue)
SHV_PEDIDO_CALLID = "$shv(pedido_callid)"      # Call-ID do INVITE suspenso
SHV_PEDIDO_AOR = "$shv(pedido_aor)"            # AoR de quem pediu para entrar
SHV_DECISAO = "$shv(pedido_decisao)"           # tecla do leader: "#" ou "*"

LEADER_AOR = "sip:%s@%s" % (config.LEADER, config.DOMINIO)
SALA_AOR = "sip:%s@%s" % (config.SALA_EQUIPA, config.DOMINIO)

# Nomes das funções que o Kamailio chama mais tarde (métodos da classe em kamailio.py)
CB_RESPOSTA = "ksr_sala_equipa_resposta"     # t_on_reply: respostas do SEMS ao leader
CB_FALHA = "ksr_sala_equipa_falha"           # t_on_failure: prazo de decisão do chefe
CB_CONTINUAR = "ksr_sala_equipa_continuar"   # t_continue: decisão do leader


def e_leader():
    return KSR.pv.get("$fU") == config.LEADER and KSR.pv.get("$fd") == config.DOMINIO


def tratar(msg):
    """Pedidos relativos à sala de equipa (To ou From = sip:team@acme.operador)."""
    metodo = KSR.pv.get("$rm")

    # Pedidos dentro de um diálogo já criado (o To tem tag): ACK, BYE, re-INVITE...
    if KSR.pv.get("$tt") is not None:
        if metodo == "BYE" and (e_leader() or (KSR.pv.get("$tU") == config.LEADER and KSR.pv.get("$td") == config.DOMINIO)):
            fechar_sala()
        return encaminhamento.pedido_em_dialogo(metodo)

    # CANCEL: quem pediu para entrar desistiu antes da resposta (RFC 3261, 9.2).
    if metodo == "CANCEL":
        if KSR.tm.t_check_trans() > 0:
            if KSR.pv.get("$ci") == KSR.pv.get(SHV_PEDIDO_CALLID):
                KSR.info("  sala de equipa: %s desistiu do pedido\n" % KSR.pv.get(SHV_PEDIDO_AOR))
                limpar_pedido()
            return encaminhamento.relay()      # o tm responde 200 ao CANCEL e 487 ao INVITE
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

    if e_leader():
        return abrir_sala()

    if KSR.pv.geti(SHV_SALA_ABERTA) != 1:
        # 503 (RFC 3261, 21.5.4): o serviço está temporariamente indisponível.
        KSR.info("  sala de equipa fechada: 503 para %s\n" % KSR.pv.get("$fu"))
        KSR.sl.send_reply(503, "Service Unavailable")
        return 1

    return pedir_autorizacao()


# ---------------------------------------------------------------------------
# Abrir e fechar a sala (cartão #8)
# ---------------------------------------------------------------------------

def abrir_sala():
    """INVITE do leader: vai para o SEMS. A sala só abre quando chegar o 200 OK
    (função resposta), para não ficar "aberta" se o SEMS falhar."""
    KSR.info("  leader entra na sala de equipa\n")
    KSR.tm.t_on_reply(CB_RESPOSTA)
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


# ---------------------------------------------------------------------------
# Pedido de acesso e decisão do leader (cartão #9)
# ---------------------------------------------------------------------------

def pedir_autorizacao():
    """Sala aberta e INVITE de quem não é o leader: suspende o INVITE e avisa o leader."""
    if KSR.pv.geti(SHV_PEDIDO_ATIVO) == 1:
        if KSR.pv.get("$ci") == KSR.pv.get(SHV_PEDIDO_CALLID):
            return 1                       # retransmissão do mesmo INVITE: ignorar
        # Só há um pedido de cada vez: o leader ainda está a decidir outro.
        # 486 (RFC 3261, 21.4.24): o destino não pode atender mais pedidos agora.
        KSR.info("  já há um pedido à espera do leader: 486 para %s\n" % KSR.pv.get("$fu"))
        KSR.sl.send_reply(486, "Busy Here")
        return 1

    contacto = contacto_do_leader()
    if contacto is None:
        KSR.sl.send_reply(480, "Temporarily Unavailable")   # leader não registado
        return 1

    # Cria a transação do INVITE e suspende-a: o Kamailio deixa de a tratar até
    # alguém chamar t_continue(). O t_suspend() responde 100 Trying sozinho e o
    # timer da transação continua a correr (se o leader não decidir: 408).
    if KSR.tm.t_newtran() < 0:
        KSR.sl.send_reply(500, "Server Internal Error")
        return 1
    KSR.tm.t_on_failure(CB_FALHA)
    if KSR.tmx.t_suspend() < 0:
        KSR.tm.t_reply(500, "Server Internal Error")
        return 1

    aor = KSR.pv.get("$fu")
    KSR.pv.seti(SHV_PEDIDO_INDEX, KSR.pv.geti("$T(id_index)"))
    KSR.pv.seti(SHV_PEDIDO_LABEL, KSR.pv.geti("$T(id_label)"))
    KSR.pv.sets(SHV_PEDIDO_CALLID, KSR.pv.get("$ci"))
    KSR.pv.sets(SHV_PEDIDO_AOR, aor)
    KSR.pv.seti(SHV_PEDIDO_ATIVO, 1)
    KSR.info("  %s pede para entrar: INVITE suspenso, MESSAGE ao leader\n" % aor)

    enviar_message_ao_leader(contacto, aor)
    return 1


def contacto_do_leader():
    """Contact registado do leader (ex.: sip:leader@172.24.0.5:5080), ou None."""
    if KSR.registrar.reg_fetch_contacts(config.TABELA_REGISTOS, LEADER_AOR, "leader") != 1:
        return None
    contacto = KSR.pv.get("$ulc(leader=>addr)")
    KSR.registrar.reg_free_contacts("leader")
    return contacto


def enviar_message_ao_leader(contacto, aor):
    """SIP MESSAGE (RFC 3428) gerada pelo próprio Kamailio, enviada diretamente para o
    Contact do leader. From = a sala de equipa, para o leader saber de onde vem."""
    cabecalhos = ("From: <%s>\r\nTo: <%s>\r\nContent-Type: text/plain;charset=UTF-8\r\n"
                  % (SALA_AOR, LEADER_AOR))
    texto = "%s pretende aceder à sala da equipa. Tecla # aceita, tecla * rejeita." % aor
    KSR.tm.t_uac_send("MESSAGE", contacto, "", "", cabecalhos, texto)


def tratar_dtmf(msg):
    """SIP INFO do leader DENTRO do diálogo com a sala de equipa (kamailio.py só chama
    esta função nesse caso). O Twinkle do leader (Leader.cfg, dtmf_transport=info) envia
        Content-Type: application/dtmf-relay
        corpo: "Signal=#\\r\\nDuration=100"   (ou "Signal=*")
    Respondemos nós 200 OK: a tecla é para o serviço, não para o SEMS."""
    tecla = None
    for linha in (KSR.pv.get("$rb") or "").splitlines():
        if linha.strip().lower().startswith("signal="):
            tecla = linha.split("=", 1)[1].strip()
    KSR.sl.send_reply(200, "OK")

    if tecla not in ("#", "*") or KSR.pv.geti(SHV_PEDIDO_ATIVO) != 1:
        KSR.info("  DTMF %s do leader sem pedido pendente: ignorado\n" % tecla)
        return 1

    KSR.info("  leader carregou em %s para %s\n" % (tecla, KSR.pv.get(SHV_PEDIDO_AOR)))
    KSR.pv.sets(SHV_DECISAO, tecla)
    # Retoma o INVITE suspenso: o Kamailio chama continuar() com esse INVITE.
    if KSR.tmx.t_continue(KSR.pv.geti(SHV_PEDIDO_INDEX), KSR.pv.geti(SHV_PEDIDO_LABEL),
                          CB_CONTINUAR) < 0:
        KSR.info("  o pedido já tinha terminado (timeout ou CANCEL)\n")
        limpar_pedido()
    return 1


def continuar(msg):
    """Corre com o INVITE que estava suspenso (chamada por t_continue)."""
    tecla = KSR.pv.get(SHV_DECISAO)
    aor = KSR.pv.get(SHV_PEDIDO_AOR)
    limpar_pedido()
    if tecla == "#":
        KSR.info("  pedido de %s ACEITE pelo leader\n" % aor)
        kpi.inc("pedidos_aceites_leader")
        KSR.tm.t_on_reply("ksr_membro_resposta")
        return encaminhamento.encaminhar_para_servidor_conf(config.SALA_EQUIPA)
    # 603 Decline (RFC 3261, 21.6.2): o destino recusou explicitamente.
    KSR.info("  pedido de %s RECUSADO pelo leader\n" % aor)
    if tecla == "*":
        kpi.inc("pedidos_recusados_leader")
    KSR.tm.t_reply(603, "Decline")
    return 1


def falha(msg):
    """Failure route (t_on_failure): a transação do INVITE terminou sem 2xx."""
    if KSR.tm.t_is_canceled() > 0:
        return 1                           # CANCEL de quem pediu: o tm responde 487
    if KSR.pv.get("$ci") == KSR.pv.get(SHV_PEDIDO_CALLID):
        # O leader não decidiu a tempo: o timer da transação suspensa expirou.
        KSR.info("  o leader não respondeu a tempo: 408\n")
        limpar_pedido()
        kpi.inc("pedidos_sem_resposta_leader")
        return 1                           # o tm responde 408 Request Timeout
    return 1


def limpar_pedido():
    KSR.pv.seti(SHV_PEDIDO_ATIVO, 0)
    KSR.pv.sets(SHV_PEDIDO_CALLID, "-")
    KSR.pv.sets(SHV_PEDIDO_AOR, "-")
    KSR.pv.sets(SHV_DECISAO, "-")
