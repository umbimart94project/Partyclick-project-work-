"""ETL: lettura CSV, normalizzazione, validazione e caricamento atomico SQLite."""
import csv, sqlite3, json
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from generate_data import ZONE, CATEGORIE
ROOT=Path(__file__).resolve().parent

def load(name,key):
    result={}; duplicates=0
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            row={k:v.strip() for k,v in row.items()}
            ident=row[key]
            if not ident: raise ValueError(f'ID vuoto: {name}')
            if ident in result:
                if result[ident]!=row: raise ValueError(f'Duplicato discordante: {ident}')
                duplicates+=1
            else: result[ident]=row
    return result,duplicates

def main():
    c,dc=load('clienti.csv','cliente_id'); f,df=load('fornitori.csv','fornitore_id')
    o,do=load('operatori.csv','operatore_id'); r,dr=load('richieste.csv','richiesta_id')
    for row in [*c.values(),*f.values(),*o.values()]:
        if row['zona'] not in ZONE: raise ValueError('Zona non valida')
    for row in f.values():
        if row['categoria'] not in CATEGORIE: raise ValueError('Categoria non valida')
    for row in o.values():
        if row['attivita'] not in CATEGORIE: raise ValueError('Attività non valida')
    dates=[date.fromisoformat(x['data_iscrizione']) for x in c.values()]
    facts=[]; normalized_states=normalized_amounts=0
    for x in r.values():
        cid,fid,oid=x['cliente_id'],x['fornitore_id'],x['operatore_id']
        if cid not in c or fid not in f or oid not in o: raise ValueError('Riferimento assente')
        if not (c[cid]['zona']==f[fid]['zona']==o[oid]['zona'] and f[fid]['categoria']==o[oid]['attivita']): raise ValueError('Assegnazione incoerente')
        ts=datetime.fromisoformat(x['data_ora']); day=ts.date()
        if day<date.fromisoformat(c[cid]['data_iscrizione']): raise ValueError('Richiesta prima dell’iscrizione')
        if not date(2026,1,1)<=day<=date(2026,6,30): raise ValueError('Data fuori periodo')
        state=x['stato'].lower(); normalized_states+=state!=x['stato']
        normalized_amounts+=',' in x['importo_euro']
        amount=Decimal(x['importo_euro'].replace(',','.'))*100
        if not amount.is_finite() or amount!=amount.to_integral_value(): raise ValueError('Importo non valido')
        mins=int(x['durata_min']) if x['durata_min'] else None
        facts.append((x['richiesta_id'],cid,fid,oid,str(day),ts.isoformat(sep=' '),int(amount),mins,state))
    tmp=ROOT/'warehouse.tmp'; tmp.unlink(missing_ok=True)
    con=sqlite3.connect(tmp)
    try:
        con.executescript((ROOT/'schema.sql').read_text(encoding='utf-8'))
        with con:
            con.executemany('INSERT INTO dim_cliente VALUES(?,?,?)',[(x['cliente_id'],x['zona'],str(date.fromisoformat(x['data_iscrizione']))) for x in c.values()])
            con.executemany('INSERT INTO dim_fornitore VALUES(?,?,?,?)',[(x['fornitore_id'],x['nome'],x['categoria'],x['zona']) for x in f.values()])
            con.executemany('INSERT INTO dim_operatore VALUES(?,?,?)',[(x['operatore_id'],x['zona'],x['attivita']) for x in o.values()])
            days=[date(2026,1,1)+timedelta(days=i) for i in range(181)]
            con.executemany('INSERT INTO dim_tempo VALUES(?,?,?,?,?)',[(str(d),d.year,d.month,d.day,d.isoweekday()) for d in days])
            con.executemany('INSERT INTO fact_richieste VALUES(?,?,?,?,?,?,?,?,?)',facts)
            if con.execute('PRAGMA foreign_key_check').fetchall(): raise ValueError('Vincoli violati')
            if con.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise ValueError('Database non integro')
    finally: con.close()
    tmp.replace(ROOT/'warehouse.sqlite')
    audit={'clienti':len(c),'fornitori':len(f),'operatori':len(o),'richieste_grezze':len(r)+dr,'richieste_caricate':len(facts),'duplicati_richieste':dr,'duplicati_dimensioni':dc+df+do,'stati_normalizzati':normalized_states,'importi_normalizzati':normalized_amounts,'giorni':181,'integrita':'ok'}
    (ROOT/'etl_report.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print(json.dumps(audit,indent=2))

if __name__=='__main__': main()
