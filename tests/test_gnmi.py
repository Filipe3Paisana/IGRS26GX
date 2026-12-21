"""Consultas reais com o gnmic e uma base de dados temporária."""

import base64
import re
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gnmi.server import iniciar
from src import kpi


class TestGet(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.bd = Path(pasta.name) / "teste.db"
        memoria = patch.object(kpi, "_contadores", None)
        memoria.start()
        self.addCleanup(memoria.stop)
        with patch.dict(os.environ, KPI_DB_PATH=str(self.bd)):
            kpi.init()
        kpi.inc("conferencias_comuns", 2)
        kpi.inc("conferencias_equipa", 3)
        servidor, porta = iniciar(self.bd, "127.0.0.1:0")
        self.addCleanup(servidor.stop, 0)
        self.destino = f"127.0.0.1:{porta}"

    def consultar(self, *args):
        return subprocess.run(
            ["gnmic", "-a", self.destino, "--insecure", "--format", "protojson",
             "get", *args], text=True, capture_output=True, timeout=15)

    def valores(self, campo, *args):
        r = self.consultar(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        notas = json.loads(r.stdout)["notification"]
        return [json.loads(base64.b64decode(u["val"][campo]))
                for nota in notas for u in nota["update"]]

    def test_catalogo(self):
        dados, = self.valores("jsonIetfVal", "--path", "/conference-control/kpis",
                              "--encoding", "json_ietf", "--type", "state")
        modelo = Path(__file__).resolve().parents[1] / "docs/yang/conference-control-kpi.yang"
        nomes = re.findall(r"leaf (\w+)\s*\{", modelo.read_text())
        self.assertEqual(len(nomes), 9)
        self.assertEqual(dados, {nome: str(kpi.ler_todos()[nome]) for nome in nomes})
        self.assertEqual(dados["conferencias_totais"], "5")

    def test_atualizacao(self):
        args = ("--path", "/conference-control/kpis/conferencias_totais")
        self.assertEqual(self.valores("jsonVal", *args), [5])
        kpi.inc("conferencias_equipa")
        self.assertEqual(self.valores("jsonVal", *args), [6])

    def test_prefixo(self):
        valores = self.valores("jsonVal", "--prefix", "/conference-control/kpis",
                               "--path", "/conferencias_comuns", "--path", "/conferencias_equipa")
        self.assertCountEqual(valores, [2, 3])

    def test_auxiliar_oculto(self):
        r = self.consultar("--path", "/conference-control/kpis/registos")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("NotFound", r.stderr)

    def test_sem_base_de_dados(self):
        self.bd.rename(self.bd.with_suffix(".offline"))
        with self.assertLogs(level="ERROR"):
            r = self.consultar("--path", "/conference-control/kpis")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Unavailable", r.stderr)
        self.assertFalse(self.bd.exists())
