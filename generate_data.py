"""Genera esclusivamente dati sintetici per PartyClick (Python 3.10+)."""
import csv
import random
from pathlib import Path
from datetime import date, datetime, timedelta
from itertools import product

ROOT = Path(__file__).resolve().parent
ZONE = ['Napoli', 'Caserta', 'Salerno', 'Avellino', 'Benevento']
CATEGORIE = ['Animazione', 'Catering', 'Fotografia', 'Allestimenti', 'Decorazioni']
PREZZI = dict(zip(CATEGORIE, [(90,240),(180,600),(140,380),(150,450),(65,220)]))
DURATE = dict(zip(CATEGORIE, [(90,180),(120,240),(90,210),(60,180),(40,120)]))

def write(name, columns, rows):
    with (ROOT / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(columns); w.writerows(rows)

def main(seed=21):
    rng = random.Random(seed)
    clients = [(f'C{i:03}', rng.choices(ZONE, [35,23,22,12,8])[0],
                str(date(2025,1,1)+timedelta(days=rng.randrange(365)))) for i in range(1,361)]
    pairs = list(product(ZONE,CATEGORIE))
    suppliers = [(f'F{i:03}', f'Partner {i:03}', c,z) for i,(z,c) in enumerate(pairs*12,1)]
    operators = [(f'O{i:03}', z,c) for i,(z,c) in enumerate(pairs*13+pairs[:5],1)]
    write('clienti.csv',['cliente_id','zona','data_iscrizione'],clients)
    write('fornitori.csv',['fornitore_id','nome','categoria','zona'],suppliers)
    write('operatori.csv',['operatore_id','zona','attivita'],operators)
    days = [date(2026,1,1)+timedelta(days=i) for i in range(181)]
    weights = [(2.3 if d.weekday()>=4 else 1)*(1.4 if d.month>=5 else 1) for d in days]
    rows=[]
    for i in range(1,581):
        cid,z,_ = rng.choice(clients[:90] if rng.random()<0.45 else clients)
        c=rng.choices(CATEGORIE,[28,22,16,19,15])[0]
        f=rng.choice([x for x in suppliers if x[2:]==(c,z)])
        o=rng.choice([x for x in operators if x[1:]==(z,c)])
        d=rng.choices(days,weights)[0]
        ts=datetime.combine(d,datetime.min.time()).replace(hour=rng.choices([10,12,15,17,19,21],[8,12,14,24,28,14])[0],minute=rng.randrange(60))
        state=rng.choices(['completata','annullata'],[90,10])[0]
        cents=rng.randint(*PREZZI[c])*100 if state=='completata' else 0
        mins=rng.randint(*DURATE[c])+(rng.randint(20,65) if rng.random()<.14 else 0) if state=='completata' else ''
        # Piccole irregolarità deliberate per dimostrare la pulizia.
        raw_state=' '+state.upper()+' ' if i%17==0 else state
        amount=f'{cents/100:.2f}'.replace('.',',') if i%13==0 else f'{cents/100:.2f}'
        rows.append((f'R{i:04}',cid,f[0],o[0],ts.isoformat(sep=' '),amount,mins,raw_state))
    rows += [rows[4],rows[29]]
    write('richieste.csv',['richiesta_id','cliente_id','fornitore_id','operatore_id','data_ora','importo_euro','durata_min','stato'],rows)
    print('360 clienti, 300 fornitori, 330 operatori, 582 richieste grezze (2 duplicati).')

if __name__=='__main__':
    main()
