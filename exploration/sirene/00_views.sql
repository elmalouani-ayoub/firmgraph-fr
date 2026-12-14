-- Views on the Sirene stock of the month being explored.
-- To explore another month, change the folder here only.
CREATE OR REPLACE VIEW unites_legales AS
SELECT * FROM read_parquet('data\sirene\2026-12\stock-stockunitelegale-parquet.parquet');

CREATE OR REPLACE VIEW etablissments AS
SELECT * FROM read_parquet('data\sirene\2026-12\stock-stocketablissement-parquet.parquet')
