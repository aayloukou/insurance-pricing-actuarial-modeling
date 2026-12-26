# Insurance Pricing & Actuarial Modeling

**Étude en préparation · R et Shiny**

Comment la fréquence et le coût moyen des sinistres contribuent-ils à la prime pure ?

Source prévue — freMTPL2freq et freMTPL2sev

## Population et qualité des données

Contrôler les identifiants de police, les expositions et les écarts entre sinistres déclarés et indemnisés.

## Méthode

Comparer Poisson et binomiale négative avec le logarithme de l’exposition en offset. Ajuster un GLM Gamma aux montants strictement positifs.

## Validation

Séparer les polices entre apprentissage et test. Comparer primes pures et charges observées par segment. Simuler des profils dans Shiny.

Le rapport HTML présentera les effectifs, les résultats vérifiés, les limites et les recommandations métier.