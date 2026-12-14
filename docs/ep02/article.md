# Épisode 2 : 100G, 200G ou 400G ? Choisir le format en pensant au jour de la coupure

*Série « TERANGA-NET : jumeau numérique d'un backbone DWDM, de la planification à la supervision », épisode 2 sur 8, par **Ing. Kabir KA***

## La question

L'épisode 1 a montré que le signal arrive partout. Reste à décider **combien de bits** on met sur chaque
longueur d'onde. Plus le format est dense, moins il faut de longueurs d'onde et de transpondeurs, mais plus
il exige de GSNR.

Le piège classique : choisir le format sur la route nominale, qui est la plus courte, puis découvrir le jour
d'une coupure que le trafic, basculé sur une route plus longue, ne passe plus.

## Les formats et leurs seuils

Transpondeur cohérent générique de la bibliothèque GNPy. Seuil = OSNR requis + **2 dB de marge système**, dans 0,1 nm.

| Format | Débit | OSNR requis | Seuil retenu |
|---|---|---|---|
| 400G 16QAM, 64 GBd | 400 Gb/s | 24 dB | **26 dB** |
| 200G QPSK, 64 GBd | 200 Gb/s | 16 dB | **18 dB** |
| 100G QPSK | 100 Gb/s | 12 dB | **14 dB** |

## Les 9 demandes

Les mêmes que sur l'écran NOC : 2,2 Tb/s au total, avec une classe de service ASON pour chacune
(DIAMANT, OR, ARGENT, CUIVRE).

Pour chaque demande :

1. **Route nominale** : la plus courte en km sur le graphe des 11 ROADM.
2. **Route de secours** : la plus courte route qui ne partage **aucune liaison** avec la nominale.
   C'est la route de protection 1+1 (DIAMANT, OR) ou la route probable de rerouting ASON (ARGENT, CUIVRE).
3. **GNPy** calcule le GSNR des deux routes : réseau conçu automatiquement, peigne complet de 62 canaux.
4. Deux stratégies de choix du format :
   - **nominal seul** : le format qui demande le moins de longueurs d'onde sur la route nominale ;
   - **robuste** : le format qui passe **aussi** sur la route de secours.

## Les résultats

| Service | Demande | Classe | GSNR nominal | GSNR secours | Nominal seul | Robuste |
|---|---|---|---|---|---|---|
| S1 Dakar → Kidira | 400G | DIAMANT | 20,2 dB | 19,6 dB | 2 × 200G | 2 × 200G |
| S2 Dakar → Touba | 400G | DIAMANT | 24,9 dB | 22,6 dB | 2 × 200G | 2 × 200G |
| S3 Dakar → Ziguinchor | 200G | OR | 21,8 dB | **17,8 dB** | 1 × 200G ✗ | **2 × 100G** |
| S4 Dakar → Saint-Louis | 400G | OR | 24,1 dB | **17,8 dB** | 2 × 200G ✗ | **4 × 100G** |
| S5 Dakar → Tambacounda | 200G | ARGENT | 22,1 dB | 18,4 dB | 1 × 200G | 1 × 200G |
| S6 Dakar → Matam | 200G | ARGENT | 20,9 dB | 19,1 dB | 1 × 200G | 1 × 200G |
| S7 Tambacounda → Kédougou | 100G | ARGENT | 25,3 dB | aucune (antenne) | 1 × 100G | 1 × 100G |
| S8 Ziguinchor → Kidira | 100G | CUIVRE | 19,9 dB | 18,3 dB | 1 × 100G | 1 × 100G |
| S9 Touba → Kaolack | 200G | OR | 25,1 dB | 22,4 dB | 1 × 200G | 1 × 200G |
| **Total** | **2,2 Tb/s** | | | | **12 λ** | **15 λ** |

✗ = le format ne passe pas sur la route de secours : le service tombe au moment de la bascule.

Trois enseignements :

- **Le 400G 16QAM ne passe nulle part de bout en bout.** Le meilleur GSNR (Tambacounda → Kédougou, 25,3 dB)
  reste sous les 26 dB. Les demandes de 400G sont donc servies en 2 × 200G QPSK.
- **Les secours de S3 et S4 ratent le 200G de 0,2 dB.** Leurs routes disjointes font plus de 1 000 km.
  Avec la stratégie « nominal seul », ces deux services OR, pourtant protégés 1+1, seraient perdus
  au premier basculement.
- **Garantir le secours coûte 3 longueurs d'onde de plus (+25 %)**, soit 6 transpondeurs supplémentaires.
  C'est le prix réel de la protection, et il faut le voir dès la planification.

## Et si on regagnait ces 0,2 dB ?

0,2 dB, c'est très peu. Plusieurs leviers existent : optimiser la puissance par canal (laissée ici à 0 dBm),
choisir un format intermédiaire, ou un régénérateur sur les routes de plus de 1 000 km.
Mais il faut aussi tenir compte du vieillissement de la fibre, qui va manger de la marge pendant 20 ans.
C'est exactement le sujet de l'**épisode 3** : puissance optimale, flexgrid, vieillissement et marges de fin de vie.

## Reproduire

```bash
git clone https://github.com/kabirmodou89-source/dwdm-digital-twin.git
cd dwdm-digital-twin
./setup_kali.sh
./run_ep02.sh
```

Résultats : `results/ep02/plan_formats.csv`, `summary.json` et les figures.

## Limites

Réseau fictif. Transpondeur générique GNPy, seuils exprimés en GSNR moyen sur le peigne
(l'écart avec le pire canal est donné dans le CSV). Pas de vieillissement ni de pénalités de filtrage
des ROADM en cascade : ce sera l'épisode 3.
