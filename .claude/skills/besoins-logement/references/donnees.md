# Répondre à une question chiffrée avec la base

Elle peut demander par exemple « combien de logements manquent en Gironde ? » ou « quels départements de Bretagne ne sont pas couverts ? ». Tu lis la base toi-même et tu réponds en phrases, sans montrer de code.

## Méthode

1. Télécharger le ou les fichiers utiles du site : `https://besoins-logement.github.io/besoins-logement/data/csv/<theme>.csv.gz` (séparateur point-virgule, UTF-8, compressé). Thèmes : territoire, population, menages, profils, logement, construction, besoins, marche, revenus, emploi, economie, equipements, risques_energie. Territoires et hiérarchie : `data/csv/territoires.csv.gz`. Définitions : `data/dictionnaire.csv`. Si le réseau ne permet pas de lire le site, utiliser les fichiers du dépôt (`docs/data/`).
2. Trouver les indicateurs dans le dictionnaire (libellé, unité, année, source) avant de calculer.
3. **Filtrer la colonne `niveau`** sur le niveau voulu : les sept niveaux sont empilés dans chaque fichier.
4. Pour un taux ou une part sur un regroupement, recalculer depuis le numérateur et le dénominateur ; jamais de moyenne de taux.
5. Une valeur vide veut dire secret statistique ou donnée absente : la signaler comme telle, ne jamais la remplacer par 0.
6. Répondre avec le chiffre, l'unité, l'année, la source en une ligne (par exemple « SDES, scénario haut, 2025 »), et une comparaison utile (région, France). Arrondir sans tromper.

## Rappels de lecture

- Le besoin en logements est un **scénario** (scénario haut du SDES), pas une prévision.
- Il n'est pas calculé sous l'EPCI : pour une commune, le dire et donner l'EPCI.
- Mayotte est hors champ pour le besoin.
- Couverture = construction actuelle (mises en chantier 2023-2025) divisée par le besoin ; ces années sont des années de crise de la construction, le dire si la conclusion en dépend.
- Pour les petites communes, les valeurs sont des ordres de grandeur.

## Si elle veut un fichier

Lui proposer d'abord la page **Explorer la base** du site (choix du thème, du niveau, des territoires et des indicateurs, puis export Excel avec une feuille « Lisez-moi »). Si la demande est plus complexe, préparer toi-même un fichier Excel lisible : une feuille de données avec des titres de colonnes en français, une feuille qui définit chaque colonne et cite les sources.
