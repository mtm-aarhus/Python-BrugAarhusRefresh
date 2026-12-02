"""Which tilladelser in kassen the sync reads again one by one
(kassen_ids_to_follow): all of them, so a change in Deskpro always reaches
kassen. The query is SQL Server's, so the test checks what it asks for."""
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
    def test_alle_tilladelser_i_kassen_laeses_igen(self):
        # Boule (28054): opsagt, ended in September, startdato changed in
        # December. Il Locale (18906): set to opsagt after its slutdato. Both
        # were left out before, and kassen never saw the change.
        cur = Cursor([28054, 18906, 40001])
        self.assertEqual(process.kassen_ids_to_follow(cur), [28054, 18906, 40001])
        sql, params = cur.kald[0]
        self.assertNotIn("WHERE", sql.upper())
        self.assertEqual(params, ())


if __name__ == "__main__":
    unittest.main()
