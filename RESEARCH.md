# Comparer quatre allocations après rotation

Étude figée le 18 décembre 2026. Les [paramètres](config/study.toml) et les [données](data/README.md) définissent une expérience historique sur indices de stratégies en USD. Les coûts sont hypothétiques. Il n’y a ni ordres passés ni capitaux gérés.

## Décider à la clôture

J’utilise janvier 2010 à décembre 2014 pour la première décision. Chaque mois t, je prends les 60 derniers vecteurs de rendements simples, t inclus. La cible s’applique à t+1. Dans [weights.csv](results/weights.csv), `through` désigne la dernière observation et `date` le mois de détention. Les 132 rendements hors échantillon vont de janvier 2015 à décembre 2025 inclus.

Le scénario central suppose l’information disponible à la clôture du mois indiqué. Cette hypothèse est optimiste pour les fonds alternatifs. Dans [lag.csv](results/lag.csv), je retarde les cibles d’un mois entier et recalcule la dérive et les coûts. Les deux variantes repartent gratuitement en février 2015. Sur 131 mois à 10 pb, le Sharpe de la variance minimale passe de 2,255 à 2,258 après décalage, celui de l’optimisation du Sharpe de 1,923 à 1,911. La révision des rendements reste possible.

## Estimer et contraindre

Je note μ la moyenne mensuelle arithmétique, Σ la covariance de Ledoit-Wolf et v = wᵀΣw. Le rétrécissement vers une matrice identité multipliée par la variance moyenne limite le bruit des covariances. J’estime les moyennes sans rétrécissement. Leur erreur peut faire basculer une position d’une borne à l’autre. Le taux sans risque est fixé à zéro, y compris pour les ratios réalisés.

| Règle | Critère mensuel |
|---|---|
| Équipondération | wᵢ = 1/10 |
| Variance minimale | minimiser v |
| Sharpe maximal | maximiser μᵀw / √v |
| Risque égal | minimiser ½ log(v) − moyenne des log(wᵢ) |

Je fixe Σᵢ wᵢ = 1 et 0 ≤ wᵢ ≤ 0,20. Pour les logarithmes, la borne numérique basse est 10⁻⁹. Sans plafond actif, annuler le gradient du dernier critère donne wᵢ(Σw)ᵢ / v = 1/10. Ce ratio mesure la part de risque de chaque indice et peut être négatif pour une couverture. Le plafond lie au moins un poids dans les 132 fenêtres de cette stratégie. L’écart maximal à la cible (`max_rc_error`) atteint 12,01 points en septembre 2016. La contrainte peut empêcher la parité exacte.

Le [solveur](src/portfolio_lab/allocation.py) utilise SLSQP, gradient analytique, au plus 500 itérations et tolérance interne 10⁻¹³. Je divise Σ par sa diagonale moyenne et μ par son maximum absolu pour stabiliser le calcul. Je contrôle son indicateur de succès, la finitude, les bornes (tolérance haute 10⁻¹⁰), le budget à 10⁻⁹ et un résidu de premier ordre. Pour l’objectif à minimiser de gradient g, je calcule gᵀ(w − z), où z remplit d’abord les poids aux plus petites composantes de g, jusqu’au plafond. Sa valeur absolue doit rester sous 10⁻⁵. C’est un contrôle de stationnarité. Il ne prouve pas à lui seul un optimum global.

Pour le Sharpe, je teste d’abord la meilleure moyenne faisable en remplissant les cinq meilleures moyennes à 20 %. Si elle est nulle ou négative (seuil numérique 10⁻¹² après mise à l’échelle), je prends la variance minimale. Même repli en cas d’échec du Sharpe ou du risque égal. Si la variance minimale échoue, je prends 1/N. Une covariance singulière déclenche cette procédure. Les colonnes `fallback` et `gap` indiquent le motif et la destination éventuels et le résidu de la solution retenue (0 par convention pour 1/N). Sur 132 décisions par stratégie, aucun repli pour chacune des trois optimisations.

La [frontière estimée](results/frontier.csv) utilise uniquement janvier 2021 à décembre 2025, y compris le dernier mois. Je minimise ½v − λμᵀw après remise à l’échelle, de λ = 0 jusqu’au portefeuille de moyenne maximale. Le graphique restitue les unités d’origine avec √(12v) et 12μᵀw. Ces estimations brutes n’entrent pas dans les performances réalisées.

## Du rendement brut au capital net

Soit r le vecteur du mois écoulé et w la cible précédente. Avant le nouvel arbitrage, le poids dérivé vaut dᵢ = wᵢ(1+rᵢ)/(1+wᵀr). Les coûts proportionnels prélevés sur le capital total ne changent pas ces proportions. La rotation unilatérale T = ½ Σᵢ |wᵢ nouveau − dᵢ| mesure les seuls achats, égaux aux ventes. La première allocation est gratuite. Je ne liquide pas le portefeuille à la fin.

Pour un tarif c en décimales (10 pb = 0,001), je débite cT fois le capital précédent puis applique le rendement brut G des nouveaux poids. Le rendement net R vaut (1 − cT)(1 + G) − 1. G inclut déjà les frais des fonds. Je n’intègre ni fiscalité, ni seuil de souscription, ni pénalité de sortie, ni impact de marché variable.

**Exemple vérifiable** dans le [snapshot](data/snapshot.csv) et [returns.csv](results/returns.csv), lignes `equal` à 10 pb. En janvier 2015, les dix rendements ont pour moyenne 1,237 %. Le capital passe de 100 à 101,237 USD. L’indice iMFT gagne 4,88 %, donc son poids dérive à 0,10 × 1,0488 / 1,01237 = 10,359849 %. Pour revenir à 10 % partout, je vends les excédents de iGBM, iMFT et iQNT, soit environ 0,216620 + 0,359849 + 0,086233 = 0,662702 % du portefeuille. Le débit vaut 101,237 × 0,001 × 0,006627024 = 0,0006709 USD. En février, G = 1,397 % et R = (1 − 0,001 × 0,006627024) × 1,01397 − 1 = 1,396328 %.

## Mesurer sur les mêmes mois

Sur n rendements nets, V₀ = 100 et Vₜ = Vₜ₋₁(1+Rₜ). Je publie les unités décimales dans [metrics.csv](results/metrics.csv), sauf les montants en USD et les ratios sans unité.

- CAGR = (Vₙ/100)^(12/n) − 1. Volatilité = √12 × écart type mensuel d’échantillon (n−1).
- Sharpe = 12 × moyenne(R) / volatilité. Sortino = 12 × moyenne(R) / √(12 × moyenne(min(R,0)²)). La cible est 0 % par mois et le dénominateur inclut les mois positifs avec une contribution nulle.
- Drawdown = Vₜ / maximum de V₀ à Vₜ − 1. Je retiens le minimum signé. Calmar = CAGR / valeur absolue de ce minimum. Une division impossible donne « non défini ».
- Rotation annuelle = 12 × moyenne(T). Frais cumulés = somme des Vₜ₋₁ cTₜ pour 100 USD au départ. L’écart de capital final avec le scénario gratuit inclut aussi le rendement perdu sur les débits.

Je coupe mécaniquement les 132 observations en deux groupes de 66, janvier 2015 à juin 2020 puis juillet 2020 à décembre 2025. Les sous-périodes repartent en base 100, avec les frais effectifs de la série continue. À 10 pb, le Sharpe de la variance minimale (1,46 puis 3,30) dépasse celui de 1/N (1,06 puis 2,47) dans les deux moitiés.

| Coût de rotation | Sharpe 1/N | Variance minimale | Sharpe maximal | Risque égal |
|---|---:|---:|---:|---:|
| 0 pb | 1,696 | 2,287 | 1,957 | 2,036 |
| 10 pb | 1,694 | 2,281 | 1,948 | 2,033 |
| 25 pb | 1,692 | 2,272 | 1,934 | 2,029 |

Le risque mesuré sur des clôtures mensuelles ignore les pertes intramensuelles. Des valorisations lissées et l’autocorrélation peuvent gonfler les ratios annualisés. Les indices ne sont pas achetables tels quels. L’univers publié peut présenter un biais de survivance et les fenêtres glissantes se recouvrent. Le classement observé n’établit ni significativité statistique ni avantage futur.

## Contrôle de reproduction

Le calcul lit le snapshot local et compare son empreinte au manifeste. Les [tests](tests/) modifient notamment des observations futures. La commande `verify` recalcule les sorties en répertoire temporaire. Elle exige le même README, les mêmes libellés, dates et code HTML, des CSV et indicateurs HTML à 10⁻⁸ près en absolu et 10⁻⁷ en relatif, et des courbes HTML à 10⁻⁵ près en absolu et 10⁻⁷ en relatif. Les PNG doivent être décodables, opaques, de dimensions suffisantes et sans métadonnées. Le rendu typographique peut dépendre de la plateforme.
