# Comment je calcule les allocations et les frais

J’ai simulé quatre portefeuilles de 100 USD avec les mêmes [rendements mensuels](data/README.md) et les mêmes [hypothèses de frais](config/study.toml). Les données ont été arrêtées le 18 décembre 2026.

## Quelles données entrent dans la décision ?

Pour fixer les poids de janvier 2015, j’utilise les rendements de janvier 2010 à décembre 2014. Pour février 2015, je retire janvier 2010 et j’ajoute janvier 2015. Je répète ce calcul jusqu’en décembre 2025, soit 132 mois de test. Dans [weights.csv](results/weights.csv), `through` indique le dernier mois observé et `date` le mois auquel s’appliquent les poids.

Ce calcul suppose qu’on connaît le rendement de décembre dès le 31 décembre. En pratique, un fonds peut le publier plus tard. J’ai donc [refait le calcul avec un mois de retard](results/lag.csv), en recalculant les transactions et les frais. Les deux portefeuilles démarrent en février 2015 sans frais d’entrée.

Sur les 131 mois communs, à 10 points de base, le décalage change peu le Sharpe de la variance minimale (2,255 puis 2,258). Pour la stratégie « Sharpe maximal », le ratio passe de 1,923 à 1,911. Ce test ne tient pas compte des révisions ultérieures.

## Les quatre règles d’allocation

Je note w les poids, μ les rendements mensuels moyens, Σ la matrice de covariance et v = wᵀΣw la variance du portefeuille. Pour limiter l’effet des erreurs d’estimation, la méthode de Ledoit-Wolf rapproche Σ d’une matrice diagonale dont chaque terme vaut la variance moyenne des indices.

Je conserve les moyennes historiques telles quelles. Elles sont sensibles aux mois qui entrent dans la fenêtre ou qui en sortent. Une variation de la moyenne peut suffire à faire passer un indice de 0 à 20 % du portefeuille. Le taux sans risque est nul pour l’optimisation et pour les ratios calculés après coup.

| Règle | Critère mensuel |
|---|---|
| Équipondération | wᵢ = 1/10 |
| Variance minimale | minimiser v |
| Sharpe maximal | maximiser μᵀw / √v |
| Risque égal | minimiser ½ log(v) − moyenne des log(wᵢ) |

La somme des poids vaut 1. Chaque poids doit rester entre 0 et 0,20. Pour calculer les logarithmes de la dernière règle, j’impose un minimum de 10⁻⁹.

La part du risque attribuée à l’indice i vaut wᵢ(Σw)ᵢ / v. Elle peut être négative si l’indice compense une partie des fluctuations du reste du portefeuille. Sans contrainte active, annuler le gradient du dernier critère donne une contribution de 1/10 par indice.

Dans les 132 allocations de la stratégie « Risque égal », au moins un indice atteint le plafond de 20 %. L’écart à la cible de 10 % est le plus marqué en septembre 2016, avec 12,01 points de pourcentage (`max_rc_error`).

### Contrôles du solveur

Le [code d’optimisation](src/portfolio_lab/allocation.py) utilise SLSQP avec un gradient analytique, une limite de 500 itérations et une tolérance interne de 10⁻¹³. Pour stabiliser le calcul, je divise Σ par la moyenne de sa diagonale et μ par la plus grande valeur absolue de ses composantes.

Après chaque calcul, je vérifie que le solveur a convergé, que les poids sont finis et positifs ou nuls, et que leur somme vaut 1 à 10⁻⁹ près. La tolérance sur le plafond est de 10⁻¹⁰.

Je vérifie aussi s’il reste une direction qui permettrait d’améliorer l’objectif au premier ordre. Si g est le gradient de la fonction à minimiser, j’attribue 20 % à chacun des cinq indices où g est le plus faible. J’appelle z ce portefeuille. La valeur absolue de gᵀ(w − z) doit être inférieure à 10⁻⁵. Ce contrôle de stationnarité ne garantit pas l’optimum global.

Avant de maximiser le Sharpe, j’attribue 20 % à chacun des cinq indices dont la moyenne est la plus élevée. Si même ce portefeuille n’a pas de rendement attendu positif (seuil de 10⁻¹² après mise à l’échelle), je retiens la variance minimale.

Je fais de même si le calcul du Sharpe maximal ou du risque égal échoue. Si la variance minimale échoue à son tour, je reviens à l’équipondération. C’est notamment le cas si la covariance est singulière. La colonne `fallback` indique la raison du repli et la règle retenue. La colonne `gap` donne le résidu de cette solution, fixé à zéro par convention pour l’équipondération. Les 396 optimisations ont abouti sans repli.

### Frontière de Markowitz fin 2025

Pour tracer la [frontière](results/frontier.csv), j’utilise les rendements de janvier 2021 à décembre 2025. Je minimise ½v − λμᵀw après mise à l’échelle. Je pars de λ = 0, qui donne la variance minimale, puis j’augmente λ jusqu’au portefeuille de rendement attendu maximal. Les axes du graphique donnent la volatilité √(12v) et le rendement moyen 12μᵀw dans leurs unités d’origine, après annualisation. Ces estimations ne servent pas à calculer les performances passées.

## Du rendement brut au capital net

Soit r le vecteur du mois écoulé et w la cible précédente. Avant le nouvel arbitrage, le poids dérivé vaut dᵢ = wᵢ(1+rᵢ)/(1+wᵀr). Les coûts proportionnels prélevés sur le capital total ne changent pas ces proportions. La rotation unilatérale T = ½ Σᵢ |wᵢ nouveau − dᵢ| mesure les seuls achats, égaux aux ventes. La première allocation est gratuite. Je ne liquide pas le portefeuille à la fin.

Pour un tarif c en décimales (10 pb = 0,001), je débite cT fois le capital précédent puis applique le rendement brut G des nouveaux poids. Le rendement net R vaut (1 − cT)(1 + G) − 1. G inclut déjà les frais des fonds. Je n’intègre ni fiscalité, ni seuil de souscription, ni pénalité de sortie, ni impact de marché variable.

### Rééquilibrage de février 2015

On peut refaire ce calcul avec les [données mensuelles](data/snapshot.csv) et les lignes `equal` à 10 pb de [returns.csv](results/returns.csv).

En janvier 2015, les dix indices gagnent en moyenne 1,237 %. Les 100 USD de départ valent donc 101,237 USD. L’indice iMFT gagne 4,88 %. Sa part passe de 10 % à 0,10 × 1,0488 / 1,01237 = 10,359849 %.

Pour revenir à 10 % sur chaque ligne, je réduis les positions sur iGBM, iMFT et iQNT. Le total vendu représente 0,216620 + 0,359849 + 0,086233 = 0,662702 % du portefeuille. Les frais s’élèvent à 101,237 × 0,001 × 0,006627024 ≈ 0,000671 USD.

En février, les dix indices gagnent en moyenne 1,397 %. Après frais, le rendement du portefeuille vaut (1 − 0,001 × 0,006627024) × 1,01397 − 1 ≈ 1,396328 %.

## Calcul des indicateurs

Pour n rendements nets, je pars de V₀ = 100 et je calcule Vₜ = Vₜ₋₁(1+Rₜ). Dans [metrics.csv](results/metrics.csv), les taux sont en décimales et les montants en USD.

- CAGR = (Vₙ/100)^(12/n) − 1. Volatilité = √12 × écart type mensuel d’échantillon (n−1).
- Sharpe = 12 × moyenne(R) / volatilité. Sortino = 12 × moyenne(R) / √(12 × moyenne(min(R,0)²)). La cible est 0 % par mois et le dénominateur inclut les mois positifs avec une contribution nulle.
- Drawdown = Vₜ / maximum de V₀ à Vₜ − 1. Je retiens le minimum signé. Calmar = CAGR / valeur absolue de ce minimum. Une division impossible donne « non défini ».
- Rotation annuelle = 12 × moyenne(T). Frais cumulés = somme des Vₜ₋₁ cTₜ pour 100 USD au départ. L’écart de capital final avec le scénario gratuit inclut aussi le rendement perdu sur les débits.

## Effet de la période et des frais

J’ai divisé les onze années en deux périodes de 66 mois, de janvier 2015 à juin 2020 puis de juillet 2020 à décembre 2025. Je repars de 100 au début de chaque période en conservant les frais effectivement calculés, y compris ceux du rééquilibrage de juillet 2020. À 10 pb, le Sharpe de la variance minimale dépasse celui de l’équipondération sur les deux périodes (1,46 contre 1,06 puis 3,30 contre 2,47).

Le tableau donne le Sharpe de chaque stratégie sur les onze ans selon le coût de rotation.

| Coût de rotation | Sharpe 1/N | Variance minimale | Sharpe maximal | Risque égal |
|---|---:|---:|---:|---:|
| 0 pb | 1,696 | 2,287 | 1,957 | 2,036 |
| 10 pb | 1,694 | 2,281 | 1,948 | 2,033 |
| 25 pb | 1,692 | 2,272 | 1,934 | 2,029 |

Une baisse suivie d’un rebond dans le même mois peut passer inaperçue. Le lissage des valorisations et l’autocorrélation des rendements peuvent aussi gonfler les ratios annualisés. Les indices ne sont pas directement négociables et leur composition peut introduire un biais de survivance. Comme deux fenêtres successives ont 59 mois en commun, les décisions sont liées. Je n’ai pas testé la significativité statistique des écarts.

## Vérifications

Le programme compare l’empreinte des données à celle du manifeste. Un des [tests](tests/) modifie les rendements futurs et vérifie que les poids déjà décidés restent les mêmes.

La commande `verify` régénère les fichiers dans un dossier temporaire. Elle compare à l’identique le README, les libellés, les dates et le code du rapport. La tolérance relative est de 10⁻⁷. La tolérance absolue est de 10⁻⁸ pour les CSV et les indicateurs du rapport, et de 10⁻⁵ pour ses courbes. Le programme contrôle aussi le format, la taille et l’absence de métadonnées des PNG. Les polices peuvent varier selon le système.
