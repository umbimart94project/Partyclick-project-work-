"""Esporta una dashboard HTML autonoma dalla vista SQLite."""
import json, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def main():
    with sqlite3.connect(ROOT/'warehouse.sqlite') as con:
        con.row_factory=sqlite3.Row
        rows=[dict(r) for r in con.execute('SELECT * FROM v_analisi ORDER BY data_ora,richiesta_id')]
    template=(ROOT/'dashboard_template.html').read_text(encoding='utf-8')
    data=json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')
    (ROOT/'index.html').write_text(template.replace('/*__DATA__*/[]',data),encoding='utf-8')
    print('Aprire index.html nel browser; non serve un server.')

if __name__=='__main__': main()
