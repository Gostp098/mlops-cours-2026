# Rapport — Lab 4 : packaging du modèle

Binôme : Hilali Mariem et Chaima Dardouri
· Dataset : `german-credit`
· Modèle : `scoring-model` v8

## 1. Comparatif des tailles

| Image | Taille | CVE HIGH + CRITICAL |
|---|---:|---:|
| `scoring-api:naive` | 2.36 GB | Non scanné (image supprimée avant le scan) |
| `scoring-api:optimized` | 535 MB | 56 HIGH, 0 CRITICAL |
| `scoring-api:bentoml` | 1.44 GB | 114 HIGH, 2 CRITICAL |

L'image optimisée est environ 4,4 fois plus petite que l'image naive.
Elle est également plus légère que l'image BentoML.

## 2. Comparatif des latences

Benchmark réalisé sur x86_64 avec Python 3.12.15 :
1 000 appels par backend après 10 appels de chauffe.

| Backend | P50 (ms) | P95 (ms) | P99 (ms) |
|---|---:|---:|---:|
| sklearn_pipeline | 6.713 | 9.923 | 12.905 |
| onnx_python | 0.099 | 0.274 | 0.374 |
| onnx_batch_100 | 0.412 | 0.634 | 1.157 |

ONNX atteint une accélération de 67,5 fois par rapport au pipeline
scikit-learn pour la latence P50 sur une ligne.

La vérification ONNX a également montré une différence maximale
de probabilité de 8.73e-08 et 100 % de décisions identiques
sur les 200 lignes testées.

## 3. Interprétation

### Pourquoi l'image optimisée est-elle plus petite ?

L'image naive utilise une image Python complète et copie largement
le projet dans le conteneur. L'image optimisée utilise `python:3.12-slim`
et un build multi-stage : les dépendances sont installées dans une étape
de construction, puis seules les dépendances et les fichiers nécessaires
à l'exécution sont copiés dans l'image finale.

Le fichier `.dockerignore` limite également le contexte de construction.
L'image finale contient uniquement l'API, le modèle ONNX, ses métadonnées
et les fichiers nécessaires à l'inférence.

### Pourquoi ONNX est-il plus rapide que scikit-learn ?

ONNX utilise un graphe de calcul optimisé exécuté par ONNX Runtime.
Cela évite une partie du surcoût Python associé au pipeline scikit-learn.
Dans notre benchmark, ONNX atteint une latence P50 de 0.099 ms,
contre 6.713 ms pour scikit-learn.

### Que montrent les scans Trivy et ModelScan ?

Trivy a détecté 56 vulnérabilités HIGH et aucune CRITICAL dans
l'image optimisée. L'image BentoML présente 114 vulnérabilités HIGH
et 2 CRITICAL. L'image naive n'a pas pu être scannée.

ModelScan a détecté une vulnérabilité CRITICAL dans `malicious.pkl` :
l'utilisation de l'opérateur `system` du module `posix`.
Cela montre qu'un fichier pickle peut contenir des opérations dangereuses.

Le scan du fichier ONNX n'a pas détecté de problème, mais ModelScan
a indiqué que le format ONNX n'avait pas été inspecté. Ce résultat
ne constitue donc pas une certification de sécurité du modèle ONNX.

## 4. Choix recommandé

Nous recommandons l'image `scoring-api:optimized` pour ce cas d'usage.
Elle est la plus légère des deux images disponibles pour comparaison,
utilise ONNX Runtime et offre une latence d'inférence très faible.

Elle possède également un utilisateur non-root, un healthcheck,
des dépendances versionnées et des labels de version.

Cependant, les 56 vulnérabilités HIGH détectées par Trivy doivent
être analysées et corrigées avant une mise en production.
L'image ne doit donc pas être considérée comme totalement sécurisée
en l'état.

## 5. Pistes d'amélioration

- Mettre à jour les dépendances et l'image de base pour réduire
  les vulnérabilités détectées par Trivy.
- Étudier la quantification INT8 du modèle ONNX, en vérifiant
  que la qualité des prédictions reste acceptable.
- Tester une image distroless pour réduire davantage la surface
  d'attaque et la taille de l'image.
- Améliorer les performances sous forte concurrence en testant
  plusieurs workers et en répétant les tests Locust.
- Surveiller la latence P95/P99, le débit et le taux d'erreurs
  avant un déploiement en production.
