# Dix indices de fonds alternatifs en USD

J’ai retenu toutes les catégories de stratégie du fichier public de PivotalPath, sans filtre de performance, de volatilité ou de corrélation. J’exclus uniquement le composite iHFC qui regroupe déjà les stratégies. Je conserve aussi les catégories qui se chevauchent. L’objectif est de comparer des règles d’allocation entre expositions différentes, avec des rendements mensuels définis de façon homogène.

Je n’ai pas identifié d’autorisation de rediffusion suffisante pour un ensemble comparable de 15 à 20 ETF ajustés. [Yahoo Finance](https://help.yahoo.com/kb/SLN2310.html) interdit la redistribution de ses informations. [PivotalPath](https://www.pivotalpath.com/hedge-fund-index/data/) autorise explicitement le partage et l’adaptation non commerciaux avec attribution. Je suis donc passé aux indices de stratégies. Il n’y a ici ni indice actions long seul ni indice obligataire traditionnel pour bâtir un 60/40 crédible.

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

## Périmètre et droits

Source © PivotalPath, indices ci-dessus, nets de frais des fonds, version de novembre 2026 extraite le 18 décembre 2026. [Fichier original figé](https://github.com/pivotalpath/publicdata/blob/554dc4ee4a0ecdb31bbd6c44a6a1c7b913e3b726/index_return.csv) · [Licence de la source](https://github.com/pivotalpath/publicdata/blob/554dc4ee4a0ecdb31bbd6c44a6a1c7b913e3b726/LICENSE) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

Le [snapshot](snapshot.csv) est une adaptation. J’ai sélectionné janvier 2010 à décembre 2025 inclus et pivoté la colonne `mtd` par mois civil et identifiant. Les 1 920 rendements simples sont en décimales (0,01 vaut 1 %). Je capitalise les rendements nets fournis, sans conversion de change, correction de cours, ajustement de dividende séparé ni comblement des trous. Ces séries ne sont pas des prix d’ETF. Aucun indice de référence tiers du fournisseur n’est repris.

Les 192 dates mensuelles doivent être complètes, uniques et ordonnées. Le lecteur rejette les valeurs non finies et celles inférieures ou égales à −100 %, incompatibles avec la dérive des poids dans ce modèle. Je contrôle le SHA-256 du CSV en UTF-8 avec fins de ligne LF avant le calcul. Le [manifeste](manifest.json) conserve aussi l’empreinte des octets d’origine. Pour reconstruire le snapshot à partir du fichier original préalablement téléchargé, exécuter `python -m portfolio_lab.data chemin/vers/index_return.csv` à la racine.

L’univers est celui du catalogue publié lors de l’extraction. L’historique ne fournit pas les catalogues ni les versions successives disponibles en temps réel. Les fonds disparus ou nouvellement déclarants, l’ajout rétrospectif de rendements et les changements de composition peuvent biaiser la comparaison. L’absence de sélection par rendement futur ne supprime pas ce risque.
