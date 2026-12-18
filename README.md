# PortfolioLab — L’optimisation améliore-t-elle le rendement par unité de risque après frais ?

J’ai comparé quatre façons de répartir 100 USD entre dix indices de fonds alternatifs. De janvier 2015 à décembre 2025, avec un coût de 10 points de base par unité de rotation, **la variance minimale obtient le meilleur Sharpe, mais l’équipondération finit avec le plus de capital**.

- **Risque.** La volatilité annuelle passe de 3,46 % à 2,31 % quand je remplace les poids égaux par la variance minimale. Le Sharpe réalisé passe de 1,69 à 2,28.
- **Rendement.** Cette baisse du risque coûte 11,24 USD de capital final pour 100 USD investis. La croissance annuelle composée passe de 5,96 % à 5,38 %.
- **Limite de l’optimisation.** Maximiser le Sharpe estimé donne un Sharpe réalisé de 1,95, avec 28,43 % de rotation par an. Le classement obtenu sur les 60 mois d’estimation ne se retrouve donc pas sur les mois suivants.

## Résultats nets sur les 132 mêmes mois

| Allocation | CAGR | Volatilité | Sharpe | Pire recul | Rotation/an | Frais (USD) | Fin (USD) |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Équipondération | 5,96 % | 3,46 % | 1,69 | -5,89 % | 5,37 % | 0,08 | 189,12 |
| Variance minimale | 5,38 % | 2,31 % | 2,28 | -4,13 % | 14,66 % | 0,22 | 177,88 |
| Sharpe maximal | 5,27 % | 2,66 % | 1,95 | -4,41 % | 28,43 % | 0,42 | 175,98 |
| Risque égal | 5,56 % | 2,68 % | 2,03 | -4,39 % | 8,74 % | 0,13 | 181,28 |

CAGR et volatilité sont annualisés. Les frais sont les débits cumulés pour 100 USD initiaux. Le pire recul est mesuré depuis le sommet précédent, en clôture mensuelle. [Tous les indicateurs, dont Sortino et Calmar](results/metrics.csv).

![Capital net en USD de décembre 2014 à décembre 2025 pour les quatre allocations](figures/wealth.png)

![Pertes mensuelles cumulées depuis le dernier sommet de chaque allocation, en pourcentage](figures/drawdown.png)

**Explorer les courbes.** GitHub affiche le code du [rapport interactif](report/portfolio-lab.html). Téléchargez le fichier avec « Download raw file », puis ouvrez-le localement dans un navigateur. Les filtres fonctionnent hors ligne.

## Les frais changent-ils la réponse ?

La variance minimale déplace 14,66 % du portefeuille par an. J’obtiens 0,22 USD de frais en onze ans au tarif central. À 0, 10 et 25 points de base, son Sharpe vaut respectivement **2,287 / 2,281 / 2,272**. Elle garde la volatilité la plus basse et le meilleur Sharpe dans les trois cas. Les frais seuls n’expliquent donc pas l’écart de capital final.

![Comparaison des Sharpe réalisés selon trois hypothèses de frais de rotation](figures/costs.png)

## Ce que j’ai testé

Chaque fin de mois, j’estime les moyennes et la covariance de Ledoit-Wolf sur cinq ans, puis j’applique les poids au mois suivant. Je limite chaque indice à 20 %, sans vente à découvert. Le taux sans risque est fixé à 0 %. Je laisse les poids dériver avant de calculer les transactions. Le premier investissement est gratuit.

La stratégie « Risque égal » vise une contribution de 10 % par indice. Avec le plafond, l’écart absolu atteint **12,01 points de pourcentage**. Le nombre de replis sur 396 optimisations est de **0**. [Poids et diagnostics](results/weights.csv) · [Rendements mensuels](results/returns.csv).

![Évolution des poids des dix indices dans les trois allocations optimisées de 2015 à 2025](figures/weights.png)

La frontière ci-dessous décrit les possibilités **estimées fin 2025**. Aucun point de cette courbe ne mesure le rendement futur.

![Frontière de Markowitz estimée sur les rendements de 2021 à 2025 sous plafond de 20 %](figures/frontier.png)

## Ce qui limite la comparaison

Sur deux moitiés de 66 mois, le Sharpe de la variance minimale passe de 1,46 à 3,30. Le niveau du ratio dépend donc fortement de la période. Les indices ne sont pas directement négociables. Leurs historiques peuvent être révisés, lisser les pertes et refléter un biais de survivance. J’ai aussi [décalé les décisions d’un mois](results/lag.csv) pour tester le délai de publication. Cela ne restitue pas les données disponibles à chaque date. Aucune performance future n’est garantie.

**Étude du 18 décembre 2026.** [Données et provenance](data/README.md) · [Protocole et calcul à la main](RESEARCH.md) · [Tests](tests/) · [Droits de réutilisation](THIRD_PARTY_NOTICES.md). Indices PivotalPath, version de novembre 2026, adaptés sous [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

## Reproduire l’étude

Depuis la racine du dépôt, dans un environnement Python 3.11 isolé et activé hors du projet, exécutez les commandes suivantes. Seule l’installation nécessite une connexion.

```powershell
python -m pip install -r requirements.lock
python -m pip install --no-deps --no-build-isolation -e .
python -m portfolio_lab reproduce
python -m pytest -q
python -m portfolio_lab verify
```

## English summary

I compare four monthly allocations across ten PivotalPath hedge fund indices.<br>
Each decision uses the previous 60 months, with a 20% cap per index.<br>
From 2015 to 2025, minimum variance earned a net Sharpe of 2.28 versus 1.69 for equal weights.<br>
Equal weighting produced the highest ending wealth at 10 basis points per unit of turnover.<br>
Revised, non-tradable indices limit the interpretation of these results.
