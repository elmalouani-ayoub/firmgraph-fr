import duckdb

con = duckdb.connect("data/sirene/sirene.duckdb")
con.sql(
    "CREATE OR REPLACE VIEW unites_legales AS"
    " SELECT * "
    "FROM read_parquet('data/sirene/2026_12/stock-stockunitelegale-parquet.parquet')"
)
con.sql(
    "CREATE OR REPLACE VIEW etablissments AS"
    " SELECT * "
    "FROM read_parquet('data/sirene/2026_12/stock-stocketablissement-parquet.parquet')"
)
