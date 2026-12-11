# FirmGraph FR
Projet portfolio : knowledge graph des entreprises françaises sur AWS (Sirene, BODACC, Wikidata).
Je prépare aussi la certification AWS Data Engineer Associate avec ce projet.

## Comment travailler avec moi
- Propose un plan et attends mon accord avant tout changement sur plusieurs fichiers.
- Pour toute chose que je fais pour la première fois, laisse un TODO(human) que j'écris moi-même.
- N'écris jamais mes messages de commit.
- Toute ressource AWS passe par Terraform (infra/). Jamais de création dans la console.
- Jamais de clé d'accès, de mot de passe ou d'identifiant dans le code.
- Ne lis pas et n'affiche pas le contenu de data/.

## Règles de données
- Uniquement des personnes morales diffusibles. Aucun nom de personne physique.
- raw/ est en ajout seul. Instantanés Sirene conservés chaque mois.
- Toute ingestion et tout chargement doivent être idempotents.
- Provenance (source, methode, confiance, created_at) sur chaque fait dérivé.

## Commandes
- Infra : cd infra && terraform plan
- Ingestion (tests) : cd ingestion && uv run pytest
- dbt : cd transform && dbt build --target dev
- Graphe : cd graph && uv run python load.py --dry-run