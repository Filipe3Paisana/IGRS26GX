"""Testes dos contadores em memória partilhada."""

import multiprocessing
import sqlite3
import subprocess
import sys
from contextlib import closing
import os
import tempfile
import unittest
from unittest.mock import patch

from src import kpi


def incrementar(sala):
    kpi.init()
    for _ in range(1000):
        kpi.inc(sala)
        kpi.inc("registos")


class TestContadores(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        ambiente = patch.dict(os.environ, KPI_DB_PATH=os.path.join(pasta.name, "kpis.db"))
        ambiente.start()
        self.addCleanup(ambiente.stop)
        memoria = patch.object(kpi, "_contadores", None)
        memoria.start()
        self.addCleanup(memoria.stop)
        kpi.init()

    def test_arranque_e_leitura(self):
        self.assertEqual(set(kpi.ler_todos().values()), {0})
        kpi.inc("conferencias_equipa", 3)
        kpi.init()
        copia = kpi.ler_todos()
        copia["conferencias_equipa"] = 0
        self.assertEqual(kpi.ler_todos()["conferencias_equipa"], 3)
        self.assertEqual(kpi.ler_todos()["conferencias_totais"], 3)
        with self.assertRaises(ValueError):
            kpi.inc("conferencias_totais")

    def test_limites(self):
        for valor in (-1, 0.5, True):
            with self.assertRaises(ValueError):
                kpi.inc("registos", valor)
        maximo = (1 << 64) - 1
        kpi.inc("conferencias_comuns", maximo)
        with self.assertRaises(OverflowError):
            kpi.inc("conferencias_equipa")
        self.assertEqual(kpi.ler_todos()["conferencias_totais"], maximo)

    def test_reinicio(self):
        # Dois intérpretes independentes usam apenas o ficheiro SQLite em comum.
        programa = """
from src import kpi
kpi.init()
print(kpi.ler_todos()["conferencias_totais"])
kpi.inc("conferencias_comuns", 2)
kpi.inc("conferencias_equipa")
"""
        for esperado in (0, 3):
            saida = subprocess.check_output([sys.executable, "-c", programa], text=True)
            self.assertEqual(int(saida), esperado)
        kpi._contadores = None
        kpi.init()
        self.assertEqual(kpi.ler_todos()["conferencias_totais"], 6)

    def test_falha_de_escrita(self):
        with closing(sqlite3.connect(os.environ["KPI_DB_PATH"])) as bd, bd:
            bd.execute("DELETE FROM kpis WHERE nome = 'registos'")
        with self.assertRaises(sqlite3.DatabaseError):
            kpi.inc("registos")
        self.assertEqual(kpi.ler_todos()["registos"], 0)

    def test_quatro_processos(self):
        contexto = multiprocessing.get_context("fork")
        salas = ("conferencias_equipa", "conferencias_comuns") * 2
        processos = [contexto.Process(target=incrementar, args=(s,)) for s in salas]
        for processo in processos:
            processo.start()
        for processo in processos:
            processo.join(60)
            self.assertEqual(processo.exitcode, 0)
        valores = kpi.ler_todos()
        self.assertEqual(valores["registos"], 4000)
        self.assertEqual(valores["conferencias_equipa"], 2000)
        self.assertEqual(valores["conferencias_comuns"], 2000)
        self.assertEqual(valores["conferencias_totais"], 4000)
        kpi._contadores = None
        kpi.init()
        self.assertEqual(kpi.ler_todos(), valores)
