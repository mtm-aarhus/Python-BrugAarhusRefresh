"""Which tilladelser in kassen the sync reads again one by one
(kassen_ids_to_follow). The query is SQL Server's, so the test checks what
it asks for, not its result."""
import sys
import types
import unittest

# process.py imports OpenOrchestrator, requests and pyodbc; none are needed here.
for navn in ("OpenOrchestrator", "OpenOrchestrator.orchestrator_connection",
             "OpenOrchestrator.orchestrator_connection.connection", "OpenOrchestrator.database",
             "OpenOrchestrator.database.queues", "requests", "pyodbc"):
    sys.modules.setdefault(navn, types.ModuleType(navn))
sys.modules["OpenOrchestrator.orchestrator_connection.connection"].OrchestratorConnection = object
sys.modules["OpenOrchestrator.database.queues"].QueueElement = object

from robot_framework import process  # noqa: E402


class Cursor:
    def __init__(self, ids):
        self.ids, self.kald = ids, []

    def execute(self, sql, *params):
        self.kald.append((sql, params))

    def fetchall(self):
        return [types.SimpleNamespace(Id=i) for i in self.ids]


class Foelg(unittest.TestCase):
    def test_afsluttede_som_kassen_stadig_har_som_godkendt_laeses_igen(self):
        # Il Locale (18906): slutdato 30-09-2026, set to "Ansøgning opsagt" in
        # Deskpro 1 December. It's no longer in the godkendt query, so the
        # sync must read it by itself, or kassen warns "står stadig som
        # Ansøgning godkendt" for ever.
        cur = Cursor([18906])
        self.assertEqual(process.kassen_ids_to_follow(cur), [18906])
        sql, params = cur.kald[0]
        self.assertIn("u.WorkflowOptionId = ?", sql)
        self.assertEqual(params, (process.OPT_WORKFLOW_GODKENDT,))

    def test_de_andre_grunde_er_der_stadig(self):
        cur = Cursor([])
        process.kassen_ids_to_follow(cur)
        sql = cur.kald[0][0]
        self.assertIn("u.GaeldendeTilOgMed IS NULL", sql)
        self.assertIn("DATEADD(month, -1", sql)
        self.assertIn("FakturaStatus = 'TilFakturering'", sql)


if __name__ == "__main__":
    unittest.main()
