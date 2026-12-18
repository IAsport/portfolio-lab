# Dix indices de fonds alternatifs en USD

PivotalPath publie chaque mois les rendements de dix stratégies de fonds alternatifs et d’un indice composite. J’ai gardé les dix stratégies, sans les trier selon leurs résultats. J’ai écarté le composite iHFC parce qu’il les regroupe déjà. Certaines stratégies restent exposées aux mêmes marchés.

J’avais prévu de travailler sur des ETF. [Yahoo Finance](https://help.yahoo.com/kb/SLN2310.html) interdit de redistribuer ses données, et je voulais que chacun puisse refaire les calculs avec le même fichier. [PivotalPath](https://www.pivotalpath.com/hedge-fund-index/data/) autorise le partage et l’adaptation à des fins non commerciales avec attribution.

Ces indices couvrent notamment le crédit et les stratégies actions qui combinent des positions acheteuses et vendeuses. Ils ne permettent pas de construire une référence classique composée de 60 % d’actions et de 40 % d’obligations.

| Colonne | PivotalPath Hedge Fund Index |
|---|---|
| iCRD | Credit |
| iEQD | Equity Diversified |
| iEQS | Equity Sector |
| iEVD | Event Driven |
| iGBM | Global Macro |
| iMFT | Managed Futures |
| iMST | Multi-Strategy |
| iQNT | Equity Quant |
| iRVI | Relative Value |
| iVOL | Volatility Trading |

## Préparation des données

J’ai téléchargé le [fichier de novembre 2026](https://github.com/pivotalpath/publicdata/blob/554dc4ee4a0ecdb31bbd6c44a6a1c7b913e3b726/index_return.csv) le 18 décembre 2026. Les données © PivotalPath sont diffusées sous [licence CC BY-NC 4.0](https://github.com/pivotalpath/publicdata/blob/554dc4ee4a0ecdb31bbd6c44a6a1c7b913e3b726/LICENSE).

Pour créer [snapshot.csv](snapshot.csv), j’ai conservé les rendements mensuels (`mtd`) de janvier 2010 à décembre 2025, avec un mois par ligne et un indice par colonne. Les 1 920 rendements sont exprimés en décimales (0,01 vaut 1 %). Ils sont déjà nets des frais des fonds. Je les capitalise en USD sans ajustement supplémentaire de dividendes ou de change. Aucune valeur manquante n’a été remplacée.

Avant de lancer les calculs, le programme compare l’empreinte SHA-256 du CSV à celle du [manifeste](manifest.json). Il vérifie que les 192 mois se suivent sans trou ni doublon et que chaque rendement est fini et strictement supérieur à −100 %.

Le manifeste contient aussi l’empreinte du fichier d’origine. Pour reconstruire le CSV à partir de cette version, lancez la commande suivante à la racine du dépôt.

```powershell
python -m portfolio_lab.data chemin/vers/index_return.csv
```

## Biais de survivance

Le catalogue de 2026 ne dit pas quels fonds figuraient dans chaque indice à l’époque. Un fonds peut disparaître, ou commencer à déclarer ses résultats en ajoutant plusieurs années d’historique. Ces changements peuvent modifier les performances passées des indices.
