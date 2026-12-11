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
- 01 Journal : n'y écris que si je le demande ou pendant /end-session, et seulement dans la note du jour. Garde mes idées et ma voix, n'invente rien.
- Ne renomme, ne déplace et ne supprime aucune note : propose-le-moi, je le fais depuis Obsidian (qui met les liens à jour).
- Ne touche jamais à .obsidian/.

## ADR
- Source de vérité : docs/adr/ du dépôt. J'écris les ADR ici, en anglais, à partir de docs/adr/template.md, nommés NNNN-short-title.md.
- Pas de [[wikilinks]] dans les ADR (GitHub ne les affiche pas) : liens Markdown relatifs uniquement.
- Un ADR accepté n'est jamais modifié, sauf status et superseded_by quand un nouvel ADR le remplace.
- Copie dans un seul sens, dépôt → vault : chaque ADR est copié tel quel dans 02 Projet/ADR/ du vault, et registre-des-decisions.md est mis à jour. Ne modifie jamais les copies du vault directement.

## Fin de session
/end-session nettoie et met en forme ce qui a été produit pendant la session (ADR, journal, LEARNING_LOG.md, CHANGELOG.md) et synchronise les ADR. Il ne committe rien.

## Commandes
- Infra : cd infra && terraform plan
- Ingestion (tests) : cd ingestion && uv run pytest
- dbt : cd transform && dbt build --target dev
- Graphe : cd graph && uv run python load.py --dry-run