**Objectif** : un projet **fini, déployé et présentable**. C'est un knowledge graph des entreprises françaises sur AWS (Sirene + BODACC + Wikidata → data lake → dbt → Neo4j), conçu dès le départ pour accueillir les modules d'extension (voir `firmgraph-modules.md`).
>
> **Méthode** : même discipline que Reading Graph. Une version = un objectif, un tag git, une définition de « fini » qui inclut ce que je dois savoir expliquer de mémoire. Claude Code m'aide, mais j'écris moi-même la première occurrence de chaque chose.

## 2. Architecture cible de la v1.0

```text
                     ┌────────────── AWS Step Functions ──────────────┐
EventBridge ────────►│ ingest_bodacc ─┐                                │
Scheduler            │ ingest_wikidata┼─► dbt build (ECS Fargate) ─► export_graph ─► load_neo4j
                     └────────────────┼────────────────────────────────┘   (Lambda)    (Lambda)
GitHub Actions (OIDC)                 │
mensuel : Sirene Parquet ─────────────┤
                                      ▼
       ┌──────────────────────── S3 (chiffré, versionné) ───────────────────────┐
       │ raw/       sirene/snapshot_month=…  bodacc/ingest_date=…  wikidata/…     │
       │ curated/   tables Iceberg (dbt)                                         │
       │ exports/   nœuds et relations pour Neo4j (Parquet / CSV)                │
       └──────────────┬──────────────────────────────────────────────────────────┘
                      │ Glue Data Catalog
               ┌──────▼──────┐     workgroup avec limite de volume scanné
               │   Athena    │◄──── dbt-athena
               └──────┬──────┘
                      ▼
               Neo4j AuraDB Free ──► démo : Bloom, Streamlit, vidéo

Transverse : Terraform · IAM au moindre privilège · Secrets Manager · CloudWatch + SNS · AWS Budgets · tags
CI/CD GitHub Actions : ruff, pytest, sqlfluff, terraform validate/plan, dbt build (env de test)
```

---

## 3. Structure du dépôt

```text
firmgraph-fr/
├── README.md                  # le document que lit le recruteur
├── CLAUDE.md                  # consignes pour Claude Code (annexe A)
├── LEARNING_LOG.md            # 3 lignes après chaque session
├── CHANGELOG.md               # Keep a Changelog
├── docs/
│   ├── architecture.md        # schéma + choix + compromis
│   ├── data-contracts.md      # schéma attendu de chaque source
│   ├── rgpd.md                # périmètre des données, exclusions
│   ├── runbook.md             # que faire quand ça casse
│   └── adr/                   # Architecture Decision Records (0001-…md)
├── infra/                     # Terraform
│   ├── main.tf  variables.tf  outputs.tf  backend.tf
│   └── modules/  (s3_lake, iam, lambda, stepfunctions, glue_athena, budgets)
├── ingestion/                 # package Python (uv, src layout)
│   ├── pyproject.toml
│   ├── src/firmgraph_ingest/
│   │   ├── sirene.py  bodacc.py  wikidata.py  s3io.py  config.py
│   │   └── handlers/          # points d'entrée Lambda
│   └── tests/  (fixtures JSON anonymisées, réponses d'API simulées)
├── transform/                 # projet dbt
│   ├── dbt_project.yml  profiles.yml.example
│   ├── models/ staging/ intermediate/ marts/ exports/
│   ├── macros/ (luhn, …)  tests/  seeds/ (naf, departements)
├── graph/
│   ├── schema.cypher          # contraintes et index
│   ├── load.py                # chargement idempotent (MERGE / UNWIND)
│   ├── queries/               # requêtes métier .cypher
│   └── ontology/              # alignement W3C ORG, export SKOS / Turtle
├── orchestration/
│   └── state_machine.asl.json # définition Step Functions
├── app/                       # démo Streamlit (v0.10)
└── .github/workflows/         # ci.yml, sirene_monthly.yml, deploy.yml
```

---

## 4. Vue d'ensemble des versions

| Version | Objectif | Effort estimé | Domaine de l'examen AWS travaillé | Tag |
|---|---|---|---|---|
| v0.1 | Dépôt, cadrage, exploration locale des 3 sources | 6 h | — | `v0.1.0` |
| v0.2 | Fondations AWS en Terraform : compte sécurisé, S3, IAM, OIDC, budget | 10 h | Sécurité et gouvernance | `v0.2.0` |
| v0.3 | Ingestion Sirene mensuelle + catalogue + Athena | 8 h | Ingestion ; gestion des stockages | `v0.3.0` |
| v0.4 | Ingestion BODACC (Lambda, historique 3 ans, idempotente) | 10 h | Ingestion et transformation | `v0.4.0` |
| v0.5 | Ingestion Wikidata (SPARQL hebdomadaire) | 5 h | Ingestion | `v0.5.0` |
| v0.6 | dbt : sources, staging, tests (Luhn, RGPD, fraîcheur) | 9 h | Transformation ; opérations (qualité) | `v0.6.0` |
| v0.7 | Résolution d'entités + marts en étoile + historique des sociétés | 10 h | Transformation ; gestion des stockages | `v0.7.0` |
| v0.8 | Orchestration de bout en bout + supervision | 9 h | Opérations et support | `v0.8.0` |
| v0.9 | Knowledge graph Neo4j + ontologie + export SKOS / RDF | 9 h | — (créneau knowledge graph) | `v0.9.0` |
| v0.10 | CI/CD, documentation publiée, démo | 7 h | Opérations | `v0.10.0` |
| **v1.0** | **Release** : revue de sécurité et de coûts, README, vidéo, publication | 5 h | Tous | **`v1.0.0`** |
| | **Total** | **≈ 88 h** | | |
