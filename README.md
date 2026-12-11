# FirmGraph FR

Knowledge graph des entreprises françaises construit sur AWS, à partir de trois sources de données ouvertes : Sirene, BODACC et Wikidata. Le projet vise l'analyse de risque KYB (*Know Your Business*) : identité des sociétés, événements légaux, liens entre entités.

Le pipeline ingère les sources dans un data lake S3, les transforme avec dbt sur Athena, puis charge le résultat dans Neo4j. L'architecture est conçue dès la v1.0 pour accueillir des modules d'extension.

## Sources de données

| Source | Contenu | Fréquence d'ingestion |
|---|---|---|
| Sirene (INSEE) | Référentiel des entreprises et établissements | Mensuelle |
| BODACC | Annonces civiles et commerciales (créations, modifications, procédures collectives) | Quotidienne, historique de 3 ans |
| Wikidata | Données complémentaires sur les sociétés (SPARQL) | Hebdomadaire |

Le schéma attendu de chaque source est décrit dans [docs/data-contracts.md](docs/data-contracts.md).

## Architecture cible (v1.0)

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

### Stack technique

- **Infrastructure** : Terraform, AWS (S3, IAM, Lambda, ECS Fargate, Step Functions, EventBridge, Glue, Athena, Secrets Manager, CloudWatch, SNS, Budgets)
- **Ingestion** : Python, géré avec uv
- **Transformation** : dbt (adaptateur dbt-athena), tables Apache Iceberg
- **Graphe** : Neo4j AuraDB, Cypher, ontologie alignée sur W3C ORG, export SKOS / RDF
- **CI/CD** : GitHub Actions avec authentification OIDC

## Principes de conception

- **Infrastructure as code** : toute ressource AWS est déclarée dans Terraform (`infra/`), aucune création manuelle dans la console.
- **Idempotence** : toute ingestion et tout chargement peuvent être rejoués sans effet de bord.
- **Immutabilité des données brutes** : la zone `raw/` est en ajout seul ; les instantanés Sirene sont conservés chaque mois.
- **Provenance** : chaque fait dérivé porte sa source, sa méthode, son niveau de confiance et sa date de création.
- **Sécurité** : IAM au moindre privilège, secrets stockés dans Secrets Manager, aucun identifiant dans le code.
- **Maîtrise des coûts** : budgets AWS et limite de volume scanné sur le workgroup Athena.

## Conformité RGPD

Le périmètre est limité aux **personnes morales** dont les données sont diffusibles. Aucun nom de personne physique n'est ingéré ni stocké. Le détail du périmètre et des exclusions sera documenté dans `docs/rgpd.md`.

## Structure du dépôt

Structure cible ; les dossiers sont créés au fil des versions.

```text
firmgraph-fr/
├── README.md
├── CHANGELOG.md               # format Keep a Changelog
├── LICENSE
├── pyproject.toml             # racine du workspace uv : groupes explore, dev, dbt
├── uv.lock  .python-version   # environnement figé
├── .pre-commit-config.yaml    # ruff, détection de secrets, terraform fmt
├── docs/
│   ├── architecture.md        # schéma, choix techniques et compromis
│   ├── data-contracts.md      # schéma attendu de chaque source, champs personnels exclus
│   ├── rgpd.md                # périmètre des données, exclusions, emplacement des filtres
│   ├── runbook.md             # procédures en cas d'incident
│   └── adr/                   # Architecture Decision Records
├── exploration/               # requêtes de profilage des sources (DuckDB)
├── infra/                     # Terraform
│   ├── bootstrap/             # bucket de l'état distant (appliqué une seule fois)
│   ├── main.tf  variables.tf  outputs.tf  backend.tf  versions.tf
│   └── modules/               # s3_lake, iam, budgets, glue_athena, lambda, network, ecs, stepfunctions
├── ingestion/                 # package Python, membre du workspace (src layout)
│   ├── pyproject.toml
│   ├── src/firmgraph_ingest/
│   │   ├── sirene.py  bodacc.py  wikidata.py  rgpd.py  s3io.py  config.py
│   │   └── handlers/          # points d'entrée Lambda
│   └── tests/                 # fixtures anonymisées, réponses d'API simulées
├── transform/                 # projet dbt
│   ├── dbt_project.yml  profiles.yml.example
│   ├── models/                # staging, intermediate, marts, exports
│   ├── macros/                # dont validation Luhn des SIREN / SIRET
│   ├── tests/
│   ├── seeds/                 # codes NAF, départements
│   └── Dockerfile             # image dbt pour ECS Fargate
├── graph/                     # membre du workspace
│   ├── pyproject.toml
│   ├── schema.cypher          # contraintes et index
│   ├── load.py                # chargement idempotent (MERGE / UNWIND)
│   ├── queries/               # requêtes métier Cypher
│   └── ontology/              # alignement W3C ORG, export SKOS / Turtle
├── orchestration/
│   └── state_machine.asl.json # définition Step Functions
├── app/                       # démo Streamlit, membre du workspace
└── .github/workflows/         # ci.yml, sirene_monthly.yml, deploy.yml
```

## Commandes

```bash
# Environnement Python (depuis la racine du dépôt)
uv sync --all-groups

# Infrastructure
cd infra && terraform plan

# Tests de l'ingestion
cd ingestion && uv run pytest

# Transformation
cd transform && dbt build --target dev

# Chargement du graphe (simulation)
cd graph && uv run python load.py --dry-run
```

## Feuille de route

Chaque version correspond à un objectif unique et à un tag git.

| Version | Objectif |
|---|---|
| v0.1 | Initialisation du dépôt, cadrage, exploration locale des trois sources |
| v0.2 | Fondations AWS en Terraform : compte sécurisé, S3, IAM, OIDC, budget |
| v0.3 | Ingestion Sirene mensuelle, catalogue Glue, Athena |
| v0.4 | Ingestion BODACC (Lambda, historique de 3 ans, idempotente) |
| v0.5 | Ingestion Wikidata (SPARQL hebdomadaire) |
| v0.6 | dbt : sources, staging, tests (Luhn, RGPD, fraîcheur) |
| v0.7 | Résolution d'entités, marts en étoile, historique des sociétés |
| v0.8 | Orchestration de bout en bout et supervision |
| v0.9 | Knowledge graph Neo4j, ontologie, export SKOS / RDF |
| v0.10 | CI/CD, documentation publiée, démo |
| v1.0 | Release : revue de sécurité et de coûts, documentation finale, vidéo de démonstration |

L'historique des changements est tenu dans [CHANGELOG.md](CHANGELOG.md).
