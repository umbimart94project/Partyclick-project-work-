# PartyClick — Business Intelligence per eventi on-demand

Prototipo didattico L-31, tema 1, traccia 21. Startup immaginaria; tutti i dati e i nomi dei partner sono sintetici. Nessun dato personale reale. Periodo: gennaio–giugno 2026.

## Avvio rapido
Aprire `index.html` in un browser anche offline. La dashboard contiene un'esportazione della vista SQL e permette di filtrare per date (estremi inclusi), zona e categoria. Nessun pacchetto esterno, account o server necessario.

## Riprodurre il progetto
Installare Python 3.10+ e salvare tutti i file nella stessa cartella, conservando i nomi. Nel terminale eseguire:

```bash
python generate_data.py
python etl.py
python app.py
python test_project.py
```

Su Windows, se necessario, sostituire `python` con `py`. Su macOS/Linux può essere `python3`. Il generatore usa seed 21; i CSV forniti sono la base di riferimento. Se si cambia seed, aggiornare i test dipendenti dai valori attesi. Il database viene ricostruito e sostituito dopo la validazione. Aprire nuovamente `index.html` dopo la rigenerazione. Non ci sono dipendenze esterne.

## File
- `generate_data.py`: generatore dei quattro CSV.
- `clienti.csv`, `fornitori.csv`, `operatori.csv`, `richieste.csv`: dati grezzi.
- `schema.sql`: quattro dimensioni, tabella dei fatti, indici e vista analitica.
- `etl.py`: normalizzazione, eliminazione duplicati identici, validazione, caricamento transazionale.
- `warehouse.sqlite`: database già pronto; `etl_report.json`: esito del caricamento.
- `queries.sql`: KPI e interrogazioni di controllo, da eseguire in SQLite (ad esempio con DB Browser for SQLite).
- `app.py`, `dashboard_template.html`: esportatore e interfaccia sorgente.
- `index.html`: dashboard autonoma eseguibile; `test_project.py`: test automatici.

## Indicatori
Una riga = una richiesta di un singolo servizio. Tutte le richieste, incluse le annullate, contano per il volume. Incassi = corrispettivo lordo simulato dei servizi completati, non utile o ricavo netto della piattaforma. Durata media = minuti effettivi dei soli completati, esclusa attesa pre-servizio. Clienti attivi = almeno un servizio completato nel filtro; ricorrenti = almeno due completati / attivi. Per insieme vuoto, durata e ricorrenza non definite. Zona = area di erogazione, coincidente per ipotesi con quella di cliente, fornitore e operatore. I filtri ricalcolano tutte le metriche nel browser; i risultati generali sono verificabili con SQL. Importi in centesimi nel database.

## GitHub
Creare un repository, ad esempio `partyclick-project-work`, e caricare i file singolarmente nella radice (Add file > Upload files). Non caricare la carriera universitaria né il PDF con dati identificativi in un repository pubblico. Facoltativamente: Settings > Pages > Deploy from a branch > main > /(root). Dopo la pubblicazione, usare il link realmente generato da GitHub Pages; il file `index.html` è autonomo. Il progetto non è ancora pubblicato su GitHub.

## Limiti
Dati artificiali e semplificati; nessuna integrazione in tempo reale, nessuna previsione di mercato, nessuna gestione storica delle dimensioni, nessuna autenticazione. Il file HTML contiene un'istantanea dei dati e va rigenerato dopo ogni nuovo caricamento. Per uso operativo reale servirebbero controlli di accesso, audit, aggiornamenti incrementali e procedure di tutela dei dati.
