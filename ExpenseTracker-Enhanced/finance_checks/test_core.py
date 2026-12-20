import unittest
import ast
import sqlite3
import importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('finance_core', ROOT / 'expense_tracker/finance.py')
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
from types import SimpleNamespace
for name in ('money','set_budget','budgets','add_rule','generate','anomalies'):
    globals()[name] = getattr(core, name)
def database():
    tree = ast.parse((ROOT / 'expense_tracker/db.py').read_text())
    schema = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SCHEMA' for t in n.targets))
    db = sqlite3.connect(':memory:')
    db.executescript(schema)
    core.init(db)
    return db
class FinanceTests(unittest.TestCase):
    def setUp(self): self.db=database()
    def tearDown(self): self.db.close()
    def expense(self,amount,day,category='Food'):
        self.db.execute('INSERT INTO expenses(description,amount,category,date,created_at) VALUES(?,?,?,?,?)',('Sample',amount,category,day,day))
    def test_budget_warning(self):
        set_budget(self.db,'2026-11','Food',100); self.expense(80,'2026-11-01'); self.assertEqual(budgets(self.db,'2026-11')[0]['status'],'Warning')
    def test_budget_exceeded(self):
        set_budget(self.db,'2026-11','Food',100); self.expense(101,'2026-11-01'); self.assertEqual(budgets(self.db,'2026-11')[0]['remaining'],'-1.00')
    def test_budget_month_isolation(self):
        set_budget(self.db,'2026-11','Food',100); self.expense(101,'2026-10-01'); self.assertEqual(budgets(self.db,'2026-11')[0]['status'],'Within budget')
    def test_invalid(self):
        for value in ['NaN','-1','0']:
            with self.assertRaises(ValueError): money(value)
    def test_recurrence(self):
        add_rule(self.db,'Internet','Bills',25,'2026-01-31'); self.assertEqual(generate(self.db,'2026-03-31'),3); self.assertEqual(generate(self.db,'2026-03-31'),0); self.assertEqual([r[0] for r in self.db.execute('SELECT date FROM expenses ORDER BY date')],['2026-01-31','2026-02-28','2026-03-31'])
    def test_anomaly(self):
        for i in range(1,6): self.expense(10,f'2026-11-{i:02}')
        self.expense(40,'2026-11-06'); self.assertEqual(len(anomalies(self.db)),1)
    def test_cold_start(self):
        self.expense(100,'2026-11-01'); self.assertEqual(anomalies(self.db),[])
if __name__=='__main__': unittest.main()
