# TERANGA-NET : jumeau numérique d'un backbone DWDM national

*De la planification à la supervision · par **Ing. Kabir KA***

**Auteur : Ing. Kabir KA**, ingénieur télécom (planification, ingénierie et supervision de réseaux optiques).

Jumeau numérique d'un **backbone optique DWDM national fictif au Sénégal** (11 ROADM),
avec un focus sur le corridor **Dakar → Kidira** (frontière malienne). Aucun matériel optique : tout est simulé sur PC
avec des outils open source, à commencer par **[GNPy](https://github.com/Telecom-Infra-Project/oopt-gnpy)**
(Telecom Infra Project).

![Carte du réseau](results/ep01/fig1_carte_reseau.png)

## Le réseau

| Élément | Détail |
|---|---|
| Sites ROADM (11) | Dakar, Thiès, Touba, Kaolack, Tambacounda, Kidira, Saint-Louis, Matam, Ziguinchor, Kolda, Kédougou |
| Axe sud | Dakar – Mbour – Fatick – Kaolack – Kaffrine – Koungheul – Tambacounda – Goudiry – Kidira (690 km) |
| Route nord (fleuve) | Thiès – Louga – Saint-Louis – Richard-Toll – Ndioum – Thilogne – Matam – Kanel – Bakel – Kidira |
| Centre / Ferlo | Thiès – Diourbel – Touba ; Touba – Kaolack ; Touba – Linguère – Ranérou – Matam |
| Casamance | Kaolack – Nioro du Rip – Bounkiling – Ziguinchor – Tanaff – Kolda – Vélingara – Tambacounda |
| Antenne | Tambacounda – Dialakoto – Mako – Kédougou (non protégée) |
| Fibre | G.652 (SSMF), 0,22 dB/km, 0,5 dB de connecteur par extrémité, spans de 61 à 115 km |
| Amplification | ILA dans chaque ville étape, booster + préampli à chaque ROADM (auto-design GNPy) |
| Spectre | Bande C, 62 canaux à 64 GBd sur grille de 75 GHz, 0 dBm/canal |

Les longueurs sont **fictives mais réalistes** (tracé routier + surlongueur), 14 OMS et 34 spans de 60 à 118 km.
Certains sites d'amplification (Thilogne, Kanel, Ranérou, Dialakoto, Mako…) gardent chaque span sous 120 km.

## La série

| # | Épisode | État |
|---|---|---|
| 1 | Concevoir le réseau et calculer le GSNR/OSNR, en nominal et après coupure | ✅ |
| 2 | Choisir le format (100G / 200G / 400G) de chaque demande, en nominal et en secours | ✅ |
| 3 | Ingénierie : puissance optimale, flexgrid, vieillissement fibre, marges de fin de vie | ⏳ |
| 4 | Simuler la télémétrie (compteurs PM, injection de pannes et de dégradations) | ⏳ |
| 5 | Superviser avec Prometheus et Grafana (dashboards, alarmes) | ⏳ |
| 6 | Comparer en continu la marge prévue et la marge mesurée | ⏳ |
| 7 | Détecter les dégradations lentes avant la panne | ⏳ |
| 8 | Boucler : re-planifier automatiquement quand une marge devient critique | ⏳ |

## Démarrage rapide (Kali Linux, Debian, Ubuntu)

```bash
git clone https://github.com/kabirmodou89-source/dwdm-digital-twin.git
cd dwdm-digital-twin
./setup_kali.sh          # crée .venv et installe GNPy
./run_ep01.sh            # épisode 1 : calcul + figures
./run_ep02.sh            # épisode 2 : formats nominal / secours
```

Autre coupure : `./run_ep01.sh --cut Goudiry-Kidira`

## Écran de simulation (NOC)

```bash
./run_twin.sh
```

Un écran de supervision s'ouvre dans le navigateur :

- carte nationale, coupure ou dégradation d'une fibre en un clic ; un clic sur un service affiche sa route nominale et sa route de secours ;
- **planification** : 9 demandes, route nominale et route disjointe, format 100G/200G/400G, marge ;
- **plan de contrôle ASON** : classes DIAMANT (1+1 + rerouting), OR (1+1), ARGENT (rerouting seul), CUIVRE (aucun),
  calcul CSPF sous contrainte de GSNR, signalisation RSVP-TE, rerouting en ~2 s, retour après WTR ;
- **Fiber Doctor (OTDR)** : trace par span comparée à la référence, localisation de la coupure au mètre près,
  détection des dérives lentes avant impact trafic ;
- supervision : alarmes, journal d'événements, GSNR mesuré en continu, spectre bande C.

Le bouton « Scénario démo » joue une séquence complète (coupure, protection, double défaut et rerouting ASON,
coupure de l'antenne non protégée, vieillissement, réparations).

Le modèle de bruit de chaque span est extrait de GNPy puis recomposé en linéaire. L'écart avec un calcul
GNPy de bout en bout est inférieur à 0,1 dB (vérifié par `app/export_twin.py`).

## Épisode 1 : résultats

| Service Dakar → Kidira | Route | Longueur | Spans | GSNR (0,1 nm) | Latence |
|---|---|---|---|---|---|
| Nominal | Dakar > Kaolack > Tambacounda > Kidira | 690 km | 8 | **20,2 dB** | 3,4 ms |
| Après coupure Kaffrine–Koungheul | Dakar > Thiès > Touba > Matam > Kidira | 756 km | 9 | **19,6 dB** | 3,7 ms |

![Évolution du GSNR](results/ep01/fig2_evolution_gsnr.png)
![GSNR par OMS](results/ep01/fig3_gsnr_par_oms.png)

Détails : [`results/ep01/`](results/ep01/) et l'article [`docs/ep01/article.md`](docs/ep01/article.md).

## Épisode 2 : résultats

9 demandes, 2,2 Tb/s. Pour chacune, GNPy calcule le GSNR de la route nominale et de la route de secours disjointe.

- **Aucune demande n'atteint le 400G** (meilleur GSNR 25,3 dB pour un seuil de 26 dB) : les 400G passent en 2 × 200G.
- Choisir le format **sur la route nominale seule** : 12 longueurs d'onde, mais **S3 et S4 tombent** en cas de bascule
  (secours à 17,8 dB pour un seuil 200G de 18 dB).
- Choisir un format qui **tient aussi en secours** : 15 longueurs d'onde (+25 %), tout le trafic survit à une coupure.

![GSNR nominal et secours](results/ep02/fig1_gsnr_nominal_secours.png)
![Longueurs d'onde par stratégie](results/ep02/fig2_lambdas_strategies.png)

Détails : [`results/ep02/`](results/ep02/) et l'article [`docs/ep02/article.md`](docs/ep02/article.md).

## Arborescence

```
topology/   sites.py (référentiel sites/spans), build_topology.py (génère le JSON GNPy)
config/     eqpt_senegal.json (bibliothèque d'équipements GNPy adaptée)
episodes/   un dossier par épisode (scripts)
results/    sorties (CSV, JSON, figures)
docs/       articles et posts LinkedIn
data/geo/   fonds de carte Natural Earth (domaine public)
```

## Limites

Réseau et longueurs fictifs, modèles d'amplis génériques de GNPy, seuils d'OSNR des
transpondeurs génériques. L'objectif est pédagogique : montrer une démarche d'ingénierie
complète et reproductible, pas de décrire un réseau réel.

## Licence

BSD 3-Clause (comme GNPy). © 2026 Ing. Kabir KA.
