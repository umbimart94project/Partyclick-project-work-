-- KPI: richieste tutte, incassi e durata solo completate, clienti attivi con almeno una completata.
SELECT COUNT(*) AS richieste,
 SUM(stato='completata') AS completate, SUM(stato='annullata') AS annullate,
 SUM(importo_centesimi)/100.0 AS incassi_euro,
 ROUND(AVG(CASE WHEN stato='completata' THEN durata_min END),2) AS durata_media,
 COUNT(DISTINCT CASE WHEN stato='completata' THEN cliente_id END) AS clienti_attivi
FROM v_analisi;
-- Ricorrenza: clienti con >=2 completate / clienti con >=1 completata.
WITH frequenze AS (SELECT cliente_id,COUNT(*) AS n FROM v_analisi WHERE stato='completata' GROUP BY cliente_id)
SELECT COUNT(*) AS attivi, SUM(n>=2) AS ricorrenti,
 ROUND(100.0*SUM(n>=2)/NULLIF(COUNT(*),0),2) AS percentuale FROM frequenze;
-- Andamento mensile, anche mesi senza richieste.
SELECT substr(t.data,1,7) AS periodo, COUNT(r.richiesta_id) AS richieste
FROM dim_tempo t LEFT JOIN fact_richieste r USING(data) GROUP BY periodo ORDER BY periodo;
-- Top 5 fornitori, a parità di importo ordinamento per ID.
SELECT fornitore_id,fornitore,SUM(importo_centesimi)/100.0 AS incassi_euro FROM v_analisi
WHERE stato='completata' GROUP BY fornitore_id,fornitore ORDER BY incassi_euro DESC,fornitore_id LIMIT 5;
-- Distribuzioni geografiche e per categoria.
SELECT zona,COUNT(*) AS richieste,SUM(importo_centesimi)/100.0 AS incassi_euro FROM v_analisi GROUP BY zona ORDER BY richieste DESC;
SELECT categoria,COUNT(*) AS richieste,SUM(importo_centesimi)/100.0 AS incassi_euro FROM v_analisi GROUP BY categoria ORDER BY richieste DESC;
-- Esempio filtrato: date inclusive, zona e categoria.
SELECT COUNT(*) AS richieste,SUM(importo_centesimi)/100.0 AS incassi_euro FROM v_analisi WHERE data BETWEEN '2026-05-01' AND '2026-06-30' AND zona='Napoli' AND categoria='Animazione';
