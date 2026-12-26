# Insurance Pricing & Actuarial Modeling

[Comparateur interactif](https://aayloukou.github.io/insurance-pricing-actuarial-modeling/#comparison) · [English summary](https://aayloukou.github.io/insurance-pricing-actuarial-modeling/en.html) · [Calculs exécutés](verification.md)

### Prime pure et charge réalisée

Montants par année-contrat sur le test. La charge observée intègre les sinistres extrêmes. Une tranche avec peu d’exposition est sensible à un seul dossier. Séparer l’analyse des sinistres courants de celle des grands sinistres avant de modifier un tarif.

Lancer `python3 render.py` depuis la racine pour régénérer les deux pages à partir des résultats enregistrés. Le module `comparison.py` contrôle les agrégats et calcule les écarts avant publication. Le bouton Imprimer / PDF utilise le navigateur.

[Rapport et simulateur en ligne](https://aayloukou.github.io/insurance-pricing-actuarial-modeling/) · [Étude R Markdown](etude.Rmd) · [Application Shiny](app.R)

**France • Responsabilité civile automobile • 677 991 polices et 26 444 sinistres**

Sur 135 599 polices réservées au test, Poisson prévoit 5 300 sinistres pour 5 302 observés. La combinaison Poisson × Gamma estime une prime pure de 159,33 € par année-contrat pour une charge observée de 198,49 €. Un seul sinistre représente 28,63 % de la charge du test.

Le scénario plafonné au 99ᵉ percentile de l’apprentissage donne 115,61 € prévus et 117,66 € observés. Il ne couvre pas la partie des sinistres supérieure au plafond. L’exemple démontre les limites d’une estimation du coût moyen sur une distribution très asymétrique.

## Lancer le tableau de bord

Depuis la racine du dépôt dans R, installer une fois les bibliothèques nécessaires puis lancer Shiny.

    install.packages(c("shiny","MASS","jsonlite","knitr"))
    shiny::runApp(".")

L’application s’appuie sur grid.csv et ne télécharge aucune police. Le rapport en ligne est autonome et utilise la même grille, sans serveur R. Le champ claims de la grille compte les contrats sinistrés d’apprentissage, pas les événements.

## Reproduire et vérifier

Depuis la racine, avec R 4.5 ou version compatible et Python 3.10+ pour le rendu HTML :

    Rscript model.R
    Rscript test.R
    python3 render.py

Le test Shiny contrôle le montant annuel, la proratisation, le changement de bonus-malus et le graphique. La reconstruction des GLM télécharge les deux fichiers publics de CASdatasets. Les empreintes dans results.json identifient la version analysée. Les résultats publiés correspondent à cette version. Après changement des données, revoir les commentaires et lancer le rendu avant publication.

## Méthodes

- Jointure par IDpol, agrégation sans multiplication des expositions, séparation 80/20 par police avec graine 2026.
- Fréquence avec exposition logarithmique en offset, Poisson et binomiale négative comparés à un tarif unique.
- Coût par sinistre avec GLM Gamma à lien logarithmique, contrôle de la queue et comparaison à une moyenne constante.
- Prime pure annuelle égale à la fréquence attendue multipliée par le coût moyen conditionnel. Les cellules rares sont signalées. Aucun chargement commercial ni actualisation.

[Documentation CASdatasets • freMTPL2](https://github.com/dutangc/CASdatasets/blob/master/man-md/freMTPL2sev.md) · Axel Loukou

