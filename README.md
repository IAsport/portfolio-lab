# PortfolioLab

Une fois les frais déduits, l’optimisation fait-elle mieux qu’une répartition à parts égales ?

De janvier 2015 à décembre 2025, j’ai testé quatre stratégies sur dix indices de fonds alternatifs. Je compte 10 points de base (pb) de frais, soit 0,10 USD pour 100 USD réalloués.

La variance minimale réduit la volatilité annuelle de **3,46 % à 2,31 %** par rapport à l’équipondération. Son ratio de Sharpe est plus élevé (2,28 contre 1,69).

Au bout de onze ans, les 100 USD de départ valent **189,12 USD** avec l’équipondération et **177,88 USD** avec la variance minimale.

En cherchant à maximiser le Sharpe sur les cinq années précédentes, j’obtiens un Sharpe de 1,95 sur la période de test. Cette stratégie se classe troisième sur quatre et affiche la plus forte rotation annuelle (28,43 %).

## Résultats après frais

| Stratégie | CAGR | Volatilité | Sharpe | Baisse max. | Rotation/an | Frais (USD) | Capital final (USD) |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Équipondération | 5,96 % | 3,46 % | 1,69 | -5,89 % | 5,37 % | 0,08 | 189,12 |
| Variance minimale | 5,38 % | 2,31 % | 2,28 | -4,13 % | 14,66 % | 0,22 | 177,88 |
| Sharpe maximal | 5,27 % | 2,66 % | 1,95 | -4,41 % | 28,43 % | 0,42 | 175,98 |
| Risque égal | 5,56 % | 2,68 % | 2,03 | -4,39 % | 8,74 % | 0,13 | 181,28 |

Le CAGR est le rendement annuel composé. Je mesure la plus forte baisse entre un sommet et un creux de fin de mois. Les frais se cumulent sur les onze ans. Le [tableau complet](results/metrics.csv) donne aussi les ratios de Sortino et de Calmar.

![Valeur des 100 USD de départ pour les quatre stratégies, de décembre 2014 à décembre 2025](figures/wealth.png)

![Écart en pourcentage entre la valeur du portefeuille et son dernier sommet mensuel](figures/drawdown.png)

GitHub affiche le code du [rapport interactif](report/portfolio-lab.html). Pour utiliser les filtres hors ligne, cliquez sur « Download raw file » et ouvrez le fichier dans un navigateur.

## D’où viennent les 11,24 USD d’écart ?

Avec la variance minimale, je réalloue en moyenne 14,66 % du portefeuille par an. Sur onze ans, les frais représentent 0,22 USD. Même sans frais, l’équipondération termine avec 11,06 USD de plus. L’essentiel de l’écart vient donc du choix des poids.

La variance minimale garde la volatilité la plus faible et le meilleur Sharpe aux trois tarifs testés. Avec des frais de 25 pb, son Sharpe est de 2,272, contre 2,287 sans frais.

![Ratio de Sharpe des quatre stratégies à 0, 10 et 25 points de base de frais](figures/costs.png)

## Comment je calcule les poids

Pour janvier 2015, j’utilise les rendements de janvier 2010 à décembre 2014. En février, je décale cette fenêtre d’un mois, et ainsi de suite. J’estime les rendements attendus par leur moyenne et la covariance par la méthode de Ledoit-Wolf. Je fixe le taux sans risque à 0 %.

Chaque indice peut peser entre 0 et 20 % du portefeuille. Pour la stratégie « Risque égal », ce plafond empêche parfois de répartir le risque à parts égales. En septembre 2016, une contribution s’écarte de 12,01 points de la cible de 10 %. Le fichier des [poids mensuels](results/weights.csv) détaille les écarts. Le solveur a convergé sans repli pour les 396 optimisations.

![Poids des dix indices dans les trois stratégies optimisées de 2015 à 2025](figures/weights.png)

La première allocation est gratuite. Pour les suivantes, je tiens compte des variations de poids dues aux [rendements du mois écoulé](results/returns.csv). Le [calcul de février 2015](RESEARCH.md) montre comment j’obtiens les frais à partir des montants vendus.

J’ai tracé la frontière de Markowitz avec les rendements de 2021 à 2025. Elle donne le rendement estimé le plus élevé pour chaque niveau de risque, avant frais.

![Rendement et volatilité estimés sur les années 2021 à 2025 avec un plafond de 20 % par indice](figures/frontier.png)

## Limites

Le Sharpe de la variance minimale varie beaucoup selon la période. Il vaut 1,46 de janvier 2015 à juin 2020 et 3,30 de juillet 2020 à décembre 2025.

On ne peut pas acheter ces indices directement. Les fonds peuvent publier leurs résultats en retard ou les réviser. J’ai [décalé les décisions d’un mois](results/lag.csv) pour tester l’effet du retard. Il reste impossible de savoir exactement quels chiffres étaient disponibles à chaque date. Les valorisations mensuelles peuvent aussi lisser les pertes, et les fonds disparus peuvent être sous-représentés.

J’ai réalisé cette étude le 18 décembre 2026 avec les [données PivotalPath de novembre 2026](data/README.md). Leur [licence CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) autorise la [réutilisation non commerciale avec attribution](THIRD_PARTY_NOTICES.md).

## Reproduire les résultats

Activez un environnement Python 3.11 créé hors du dépôt, puis lancez ces commandes à la racine du projet. Après l’installation, le calcul et les [tests](tests/) fonctionnent sans connexion.

```powershell
python -m pip install -r requirements.lock
python -m pip install --no-deps --no-build-isolation -e .
python -m portfolio_lab reproduce
python -m pytest -q
python -m portfolio_lab verify
```

## English summary

I compared four ways to allocate 100 USD across ten PivotalPath hedge fund indices from 2015 to 2025.<br>
Each month I used the previous five years of returns and capped each weight at 20%.<br>
At 10 basis points per unit of turnover, minimum variance had a Sharpe ratio of 2.28, compared with 1.69 for equal weights.<br>
The equally weighted portfolio finished 11.24 USD ahead of minimum variance.<br>
The indices cannot be traded directly, and the published returns may include later revisions.
