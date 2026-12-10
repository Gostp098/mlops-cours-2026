# Rapport comparatif — Kubeflow Pipelines vs Airflow (Lab 2)

**Binôme :** Hilali Mariem et Chaima Dardouri · **Date :** 10/12/2026 · **Machine :** 4 CPU, 11 GiB RAM, Ubuntu 24.04.3 LTS ·
**Dataset :** german-credit

## 1. Contexte

Ce laboratoire compare deux orchestrateurs pour un pipeline de machine learning de scoring de crédit. Le pipeline comprend six étapes : ingestion, validation, préparation des variables, entraînement, évaluation et enregistrement du modèle. Il utilise le dataset german-credit, composé de 1 000 lignes et 20 variables. Les composants sont exécutés dans des conteneurs à partir de l'image localhost:5001/scoring-pipeline:1.0.0. Avec Kubeflow Pipelines (KFP), les étapes s'exécutent sur un cluster Kubernetes local Kind. Un DAG équivalent a été créé avec Airflow et KubernetesPodOperator, afin de réutiliser la même image et le même code métier. Le pipeline KFP a été téléversé et exécuté avec succès. Le DAG Airflow a été écrit et sa syntaxe Python vérifiée, mais Airflow n'a pas pu être installé complètement.

## 2. Résultats quantitatifs

| Mesure | KFP | Airflow |
|---|---|---|
| Installation de zéro (temps) | Non mesuré | Installation non terminée |
| Premier pipeline réussi (temps) | Non mesuré | Non exécuté |
| Relance avec les mêmes paramètres / caching (temps) | Non mesuré | Non exécuté |
| Hot-reload (temps) | Non mesuré | Non exécuté |
| Taille du code (lignes) | 322 | 75 |
| Mémoire observée (Go) | Environ 4,41 GiB pour les conteneurs Kind et registry | Non mesurée |

Les 322 lignes KFP correspondent à pipelines/components.py (217 lignes) et pipelines/scoring_pipeline.py (105 lignes). Le DAG Airflow dags/scoring_dag.py contient 75 lignes. Ces nombres représentent la taille totale des fichiers, et non uniquement le code spécifique à l'orchestrateur. La mesure mémoire provient de docker stats --no-stream : les trois nœuds Kind consommaient environ 4,37 GiB et le registry environ 0,05 GiB. Cette mesure inclut l'infrastructure du cluster et ne représente pas uniquement KFP.

Le run KFP réussi a produit un modèle Logistic Regression avec un ROC AUC de 0,8094, une Average Precision de 0,6463, un F1-score de 0,5699 et un coût métier de 108. Le run a été suivi dans MLflow avec le tag launched_by=kfp et le modèle scoring-model a été enregistré.

## 3. Analyse qualitative

### Developer experience

KFP propose une interface graphique qui permet de visualiser le pipeline, ses composants, leurs entrées et sorties ainsi que leurs journaux. Les composants typés facilitent le passage des artefacts. Airflow repose sur des DAGs Python et permet de définir clairement les dépendances entre tâches. Il utilise XCom pour les petits objets et S3 pour les artefacts. Son installation nécessite toutefois plusieurs services. Dans ce laboratoire, l'installation n'a pas abouti à cause d'échecs répétés de téléchargement de l'image Docker Airflow.

### Scaling et debugging

KFP s'intègre à Kubernetes et exécute les composants dans des pods. Airflow avec KubernetesPodOperator peut également lancer une tâche dans un pod distinct. Les deux approches peuvent donc distribuer les traitements, mais aucun test de parallélisme ou de montée en charge n'a été réalisé. Pour le debugging, KFP permet de consulter les logs de chaque composant depuis l'interface des runs. Airflow propose également des logs par tâche. La comparaison pratique du debugging n'a cependant pas été possible sans exécution Airflow.

## 4. Recommandation

KFP convient particulièrement aux projets centrés sur le machine learning, qui nécessitent des pipelines reproductibles, le suivi des artefacts, le caching et l'intégration avec Kubernetes et MLflow. Airflow est adapté à l'orchestration de workflows de données plus généraux, à la planification et à la coordination de tâches provenant de systèmes différents. Le choix dépend des besoins du projet, des compétences de l'équipe et de l'infrastructure disponible. Pour ce laboratoire, KFP est le seul outil dont l'exécution a été validée.

## 5. Limites de la comparaison

Cette comparaison ne constitue pas un benchmark complet. Airflow n'a pas été installé jusqu'au bout à cause de problèmes de téléchargement d'image Docker ; son DAG a seulement été créé et vérifié syntaxiquement. Aucun run Airflow ni test de caching, de debugging ou de mémoire n'a donc été réalisé. Les durées d'installation, d'exécution et de hot-reload n'ont pas été chronométrées pour KFP non plus. La relance KFP nécessaire pour observer le caching n'a pas encore été validée. Enfin, KFP a été testé sur un cluster Kind local et non sur un vrai cluster GKE. Les résultats ne permettent donc pas de conclure à une supériorité générale de l'un des deux orchestrateurs.
