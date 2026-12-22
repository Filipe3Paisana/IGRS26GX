# Ponto de entrada KEMI (Python) do Kamailio – ConferenceControl 2.0
# Responsável: A
#
# Este ficheiro só DECIDE para que módulo vai cada pedido SIP.
# A lógica de cada funcionalidade está no módulo de cada pessoa:
#   registo.py      REGISTER e chamadas básicas entre utilizadores acme   (A)
#   sala_comum.py   sip:common@acme.operador                              (B)
#   pin.py          MESSAGE para sip:validar@acme.operador                (B)
#   sala_equipa.py  sip:team@acme.operador, MESSAGE ao leader, DTMF       (C)
#   kpi.py          contadores: kpi.inc("nome")                           (D)
# Funções partilhadas:
#   config.py           constantes (domínio, AoR das salas, servidor de conferências)
#   encaminhamento.py   relay, pedidos em diálogo, envio para o servidor de conferências
#
# Estrutura obrigatória do KEMI (igual à dos labs): mod_init() devolve um
# objeto com child_init, ksr_request_route, ksr_reply_route e ksr_onsend_route.

import KSR as KSR

import config
import encaminhamento
import registo
import sala_comum
import sala_equipa
import pin
import kpi


def mod_init():
    KSR.info("===== ConferenceControl 2.0: init (dominio %s) =====\n" % config.DOMINIO)
    return kamailio()


def dominio_do_pedido(metodo):
    """Devolve o domínio de quem faz o pedido.

    - REGISTER: domínio do To ($td). Pelo RFC 3261 (10.2) o To de um REGISTER
      contém o AoR cujo registo se pretende criar/alterar; é esse AoR que tem
      de pertencer a acme.operador.
    - Restantes pedidos: domínio do From ($fd), que identifica o originador do
      pedido (RFC 3261, 8.1.1.3).
    """
    return KSR.pv.get("$td") if metodo == "REGISTER" else KSR.pv.get("$fd")


def sala_do_pedido():
    """Devolve o nome da sala de conferências a que o pedido diz respeito, ou None.

    Usamos o cabeçalho To ($tU) e não o Request-URI ($rU) porque:
      - num pedido inicial (INVITE) os dois coincidem (sip:common@acme.operador);
      - num pedido dentro do diálogo (BYE, ACK, INFO) o R-URI passa a ser o Contact
        do servidor de conferências, mas o To/From mantêm-se (RFC 3261, 12.2.1.1).
    Se o pedido vier do lado do servidor de conferências (ex.: BYE do SEMS), a sala
    aparece no From ($fU), por isso também verificamos esse campo.
    """
    salas = (config.SALA_COMUM, config.SALA_EQUIPA)
    for pv in ("$tU", "$fU"):
        user = KSR.pv.get(pv)
        if user in salas:
            return user
    return None


class kamailio:
    def __init__(self):
        KSR.info("===== kamailio.__init__\n")
        kpi.init()

    def child_init(self, rank):
        return 0

    def ksr_request_route(self, msg):
        metodo = KSR.pv.get("$rm")
        KSR.info("%s %s  From: %s  To: %s\n" % (
            metodo, KSR.pv.get("$ru"), KSR.pv.get("$fu"), KSR.pv.get("$tu")))

        # 0) Segurança: só o domínio acme.operador acede a qualquer funcionalidade.
        #    403 Forbidden (RFC 3261, 21.4.4): o servidor percebeu o pedido mas
        #    recusa-se a satisfazê-lo, e autenticar-se não muda nada (ao contrário
        #    de 401/407). É o código para "o uso do serviço é proibido".
        if dominio_do_pedido(metodo) != config.DOMINIO:
            KSR.info("  dominio externo (%s): 403\n" % dominio_do_pedido(metodo))
            if metodo != "ACK":          # um ACK nunca tem resposta (RFC 3261, 17.1.1.3)
                kpi.inc("registos_rejeitados" if metodo == "REGISTER" else "pedidos_dominio_externo")
                KSR.sl.send_reply(403, "Forbidden")
            return 1

        # 1) REGISTER: registo / deregisto
        if metodo == "REGISTER":
            return registo.tratar(msg)

        # 2) MESSAGE para sip:validar@...: validação por PIN
        if metodo == "MESSAGE" and KSR.pv.get("$rU") == config.VALIDAR:
            return pin.tratar(msg)

        # 3) A entrada na sala comum depende do Request-URI público.
        if metodo == "INVITE" and KSR.pv.get("$tt") is None:
            if KSR.pv.get("$rU") == config.SALA_COMUM and KSR.pv.get("$rd") == config.DOMINIO:
                return sala_comum.tratar(msg)
            if sala_do_pedido() == config.SALA_COMUM:
                return registo.chamada_basica(msg)

        # O Route e o Contact guiam os pedidos seguintes; os cabeçalhos
        # To/From ainda identificam a sala mesmo depois de o R-URI mudar.
        sala = sala_do_pedido()
        if sala == config.SALA_COMUM:
            return sala_comum.tratar(msg)
        if sala == config.SALA_EQUIPA:
            # INFO do leader DENTRO do diálogo com a sala de equipa = tecla # ou *
            # (DTMF por SIP INFO: Content-Type application/dtmf-relay, corpo "Signal=#").
            # Nesse diálogo foi o leader que fez o INVITE, por isso From = leader e
            # To = sip:team@acme.operador; o To não muda dentro do diálogo
            # (RFC 3261, 12.2.1.1). Um INFO do leader noutra chamada (ex.: leader -> bob)
            # não entra aqui: segue como pedido normal do diálogo (passo 4).
            if metodo == "INFO" and KSR.pv.get("$fU") == config.LEADER:
                return sala_equipa.tratar_dtmf(msg)
            return sala_equipa.tratar(msg)

        # 4) Tudo o resto: chamadas normais entre utilizadores acme
        return registo.chamada_basica(msg)

    def ksr_reply_route(self, msg):
        return 1
    
    # Funções que o módulo tm chama mais tarde pelo nome (sala de equipa, C):
    # t_on_reply() e t_on_failure() recebem o nome de um método deste objeto,
    # como o ksr_request_route.
    def ksr_falha_sems(self, msg):
        return encaminhamento.falha_sems()

    def ksr_sala_equipa_continuar(self, msg):
        return sala_equipa.continuar(msg)

    def ksr_sala_comum_resposta(self, msg):
        return sala_comum.resposta(msg)

    def ksr_sala_equipa_resposta(self, msg):
        return sala_equipa.resposta(msg)

    def ksr_sala_equipa_falha(self, msg):
        return sala_equipa.falha(msg)
    
    def ksr_onsend_route(self, msg):
        return 1
