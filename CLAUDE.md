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

## Vault Obsidian
La documentation et mes notes vivent dans un vault Obsidian (chemin dans .claude/settings.local.json), pas dans ce dépôt.
- Avant de créer ou modifier une note, applique les règles de Accueil.md et pars du modèle de 90 Modeles/ (remplace {{date:...}} par la vraie date).
- Noms de fichiers en minuscules, avec tirets, sans accents ; le nom lisible va dans aliases. Propriété type obligatoire.
- Liens internes en [[wikilinks]] uniquement. Toute nouvelle note est liée depuis au moins une note existante.
- 03 Concepts : j'écris la définition avec mes mots. Tu peux créer la note, les exemples et les liens, mais laisse TODO(human) dans « Définition ».
- 01 Journal : n'y écris que si je le demande, et ne réécris jamais une entrée existante.
- ADR : un ADR accepté n'est jamais modifié. Toute nouvelle décision met à jour registre-des-decisions.md.

## Synchronisation des ADR
- Source de vérité : le vault (02 Projet/ADR/). docs/adr/ du dépôt en est une copie, dans un seul sens : vault → dépôt.
- Seuls les ADR au statut « accepté » ou « remplacé » sont copiés, tels quels et sous le même nom (NNNN-titre-court.md). Le registre et les ADR « proposé » ou « abandonné » restent dans le vault.
- Dès qu'un ADR passe à « accepté », ou qu'un ancien ADR passe à « remplacé » (remplace_par renseigné), mets à jour sa copie dans docs/adr/ dans la même session.
- Ne modifie jamais un ADR directement dans docs/adr/. Si les deux versions diffèrent, signale-le-moi au lieu de choisir laquelle garder.
- Ne renomme, ne déplace et ne supprime aucune note : propose-le-moi, je le fais depuis Obsidian (qui met les liens à jour).
- Ne touche jamais à .obsidian/.

## Commandes
- Infra : cd infra && terraform plan
- Ingestion (tests) : cd ingestion && uv run pytest
- dbt : cd transform && dbt build --target dev
- Graphe : cd graph && uv run python load.py --dry-run