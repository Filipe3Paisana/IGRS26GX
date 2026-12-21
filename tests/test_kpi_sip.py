"""Verificar os pontos de contagem SIP com uma simulação da interface KEMI."""

import sys
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


class TestIndicadoresSIP(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        ambiente = patch.dict(os.environ, KPI_DB_PATH=os.path.join(pasta.name, "kpis.db"))
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.ksr = MagicMock()
        self.ksr.tm.t_is_canceled.return_value = -1
        self.ksr.tm.t_relay.return_value = 1
        self.pv = {}
        self.ksr.pv.get.side_effect = self.pv.get
        self.ksr.pv.geti.side_effect = self.pv.get
        self.ksr.pv.sets.side_effect = self.pv.__setitem__
        self.ksr.pv.seti.side_effect = self.pv.__setitem__
        src = str(Path(__file__).resolve().parents[1] / "src")
        with patch.object(sys, "path", [src] + sys.path), patch.dict(sys.modules, KSR=self.ksr):
            import kamailio
            self.app = kamailio.kamailio()
            self.ler = kamailio.kpi.ler_todos
            self.equipa = kamailio.sala_equipa
            self.comum = kamailio.sala_comum

    def test_dominio(self):
        for metodo in ("REGISTER", "INVITE", "ACK"):
            self.pv["$rm"] = metodo
            self.app.ksr_request_route(None)
        self.assertEqual(self.ler()["registos_rejeitados"], 1)
        self.assertEqual(self.ler()["pedidos_dominio_externo"], 1)

    def test_sala_comum(self):
        self.pv["$rm"] = "INVITE"
        self.comum.tratar(None)
        self.assertEqual(self.ler()["conferencias_totais"], 0)
        nome = self.ksr.tm.t_on_failure.call_args[0][0]
        for codigo in (408, 503, 504, 403, 486, 603):
            self.pv["$T_reply_code"] = codigo
            getattr(self.app, nome)(None)
        self.ksr.tm.t_is_canceled.return_value = 1
        self.pv["$T_reply_code"] = 408
        getattr(self.app, nome)(None)
        self.assertEqual(self.ler()["conferencias_falhadas"], 3)

    def test_decisoes(self):
        for tecla in ("#", "*"):
            self.pv[self.equipa.SHV_DECISAO] = tecla
            getattr(self.app, self.equipa.CB_CONTINUAR)(None)
        self.assertEqual(self.ler()["pedidos_aceites_leader"], 1)
        self.assertEqual(self.ler()["pedidos_recusados_leader"], 1)

    def test_prazo_do_chefe(self):
        self.pv.update({"$ci": "pedido", self.equipa.SHV_PEDIDO_CALLID: "pedido"})
        self.app.ksr_sala_equipa_falha(None)
        self.assertEqual(self.ler()["pedidos_sem_resposta_leader"], 1)
        self.assertEqual(self.ler()["conferencias_falhadas"], 0)

    def test_ocupacao_comum(self):
        self.pv["$rm"] = "INVITE"
        self.comum.tratar(None)
        resposta = getattr(self.app, self.ksr.tm.t_on_reply.call_args[0][0])
        self.pv.update({"$ci": "a", "$ft": "alice", "$tt": "sems", "$rs": 180})
        resposta(None)
        self.assertEqual(self.ler()["conferencias_comuns"], 0)
        self.pv["$rs"] = 200
        resposta(None)
        resposta(None)
        self.pv.update({"$ci": "b", "$ft": "bob"})
        resposta(None)
        self.assertEqual(self.ler()["conferencias_totais"], 1)
        self.ksr.rr.loose_route.return_value = 1
        self.pv.update({"$rm": "BYE", "$ft": "sems", "$tt": "bob"})
        self.comum.tratar(None)
        self.comum.tratar(None)
        self.pv.update({"$ci": "a", "$ft": "alice", "$tt": "sems"})
        self.comum.tratar(None)
        self.pv.update({"$rm": "INVITE", "$ci": "c"})
        resposta(None)
        self.assertEqual(self.ler()["conferencias_totais"], 2)
