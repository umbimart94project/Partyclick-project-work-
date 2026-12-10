"""Controlli ripetibili con la sola libreria standard."""
import sqlite3, csv, unittest, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class ProjectTests(unittest.TestCase):
    def setUp(self): self.db=sqlite3.connect(ROOT/'warehouse.sqlite')
    def tearDown(self): self.db.close()
    def test_counts(self):
        for table,count in [('dim_cliente',360),('dim_fornitore',300),('dim_operatore',330),('dim_tempo',181),('fact_richieste',580),('v_analisi',580)]:
            self.assertEqual(self.db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0],count)
    def test_integrity(self):
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_rules(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM v_analisi WHERE (stato='annullata' AND (importo_centesimi!=0 OR durata_min IS NOT NULL)) OR (stato='completata' AND (durata_min IS NULL OR durata_min<=0 OR importo_centesimi<=0))").fetchone()[0],0)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM fact_richieste r JOIN dim_cliente c USING(cliente_id) JOIN dim_fornitore f USING(fornitore_id) JOIN dim_operatore o USING(operatore_id) WHERE c.zona!=f.zona OR c.zona!=o.zona OR f.categoria!=o.attivita OR r.data<c.data_iscrizione').fetchone()[0],0)
    def test_reconciliation(self):
        with (ROOT/'richieste.csv').open(encoding='utf-8',newline='') as f: rows={r['richiesta_id']:r for r in csv.DictReader(f)}
        from decimal import Decimal
        self.assertEqual(sum(int(Decimal(r['importo_euro'].replace(',','.'))*100) for r in rows.values()),self.db.execute('SELECT SUM(importo_centesimi) FROM fact_richieste').fetchone()[0])
    def test_filter(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*),SUM(importo_centesimi) FROM v_analisi WHERE data BETWEEN '2026-05-01' AND '2026-06-30' AND zona='Napoli' AND categoria='Animazione'").fetchone(),(25,367600))
    def test_sql(self):
        for query in (ROOT/'queries.sql').read_text(encoding='utf-8').split(';'):
            if query.strip(): self.db.execute(query).fetchall()
    def test_export(self):
        html=(ROOT/'index.html').read_text(encoding='utf-8'); data=json.loads(html.split('const rows=',1)[1].split(';const $=',1)[0]); self.assertEqual(len(data),580)
        self.assertEqual(sum(r['importo_centesimi'] for r in data),self.db.execute('SELECT SUM(importo_centesimi) FROM v_analisi').fetchone()[0])
if __name__=='__main__': unittest.main(verbosity=2)
