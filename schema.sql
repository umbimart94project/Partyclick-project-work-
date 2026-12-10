PRAGMA foreign_keys = ON;
CREATE TABLE dim_cliente(cliente_id TEXT PRIMARY KEY, zona TEXT NOT NULL, data_iscrizione TEXT NOT NULL);
CREATE TABLE dim_fornitore(fornitore_id TEXT PRIMARY KEY, nome TEXT NOT NULL, categoria TEXT NOT NULL, zona TEXT NOT NULL);
CREATE TABLE dim_operatore(operatore_id TEXT PRIMARY KEY, zona TEXT NOT NULL, attivita TEXT NOT NULL);
CREATE TABLE dim_tempo(data TEXT PRIMARY KEY, anno INTEGER NOT NULL, mese INTEGER NOT NULL, giorno INTEGER NOT NULL, giorno_settimana INTEGER NOT NULL);
CREATE TABLE fact_richieste(
 richiesta_id TEXT PRIMARY KEY,
 cliente_id TEXT NOT NULL REFERENCES dim_cliente(cliente_id),
 fornitore_id TEXT NOT NULL REFERENCES dim_fornitore(fornitore_id),
 operatore_id TEXT NOT NULL REFERENCES dim_operatore(operatore_id),
 data TEXT NOT NULL REFERENCES dim_tempo(data),
 data_ora TEXT NOT NULL,
 importo_centesimi INTEGER NOT NULL CHECK(importo_centesimi>=0),
 durata_min INTEGER,
 stato TEXT NOT NULL CHECK(stato IN ('completata','annullata')),
 CHECK((stato='completata' AND durata_min IS NOT NULL AND durata_min>0 AND importo_centesimi>0) OR (stato='annullata' AND durata_min IS NULL AND importo_centesimi=0))
);
CREATE INDEX idx_fact_data ON fact_richieste(data);
CREATE INDEX idx_fact_cliente ON fact_richieste(cliente_id);
CREATE INDEX idx_fact_fornitore ON fact_richieste(fornitore_id);
CREATE INDEX idx_fact_operatore ON fact_richieste(operatore_id);
CREATE VIEW v_analisi AS SELECT r.richiesta_id,r.cliente_id,r.fornitore_id,r.operatore_id,t.data,t.anno,t.mese,t.giorno_settimana,r.data_ora,c.zona,f.categoria,f.nome AS fornitore,r.importo_centesimi,r.durata_min,r.stato
FROM fact_richieste r JOIN dim_cliente c USING(cliente_id) JOIN dim_fornitore f USING(fornitore_id) JOIN dim_operatore o USING(operatore_id) JOIN dim_tempo t USING(data);
