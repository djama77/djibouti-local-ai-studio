# Djibouti Local AI Studio

**Version applicative : 0.4.0** · Windows 11 · priorité au fonctionnement local

## Présentation

Djibouti Local AI Studio regroupe six modules dans une interface Streamlit locale : assistant IA général, assistant documentaire, bibliothèque intelligente, générateur de rapports, recherche dans les dossiers choisis du PC, dictée et transcription audio.

Le cahier des charges complet V2.1 figure plus bas dans ce README. Le code fournit une première intégration des fonctions. Les performances et la compatibilité doivent encore être testées sur l'ordinateur Windows 11 de référence (8 Go de RAM).

## Modules intégrés

| Module | Fonctions disponibles dans le code |
|---|---|
| Assistant IA général | Dialogue GPT4All local, historique SQLite |
| Assistant documentaire | Import PDF/DOCX/TXT, extraction du texte, résumé et questions via le modèle local |
| Bibliothèque | Enregistrement et recherche des références, mots-clés et notes |
| Générateur de rapports | Rédaction assistée et export TXT/DOCX/PDF |
| Recherche PC | Recherche par nom/type dans un dossier choisi, ouverture à la demande |
| Dictée/transcription | Enregistrement microphone ou import audio, transcription locale facultative via faster-whisper |

**Important :** ces fonctions ne sont pas encore validées sur le PC de l'utilisateur. La transcription nécessite l'installation séparée de faster-whisper et le téléchargement initial de son modèle. La recherche PC actuelle filtre les noms et extensions ; l'indexation sémantique du contenu des fichiers bureautiques n'est pas encore implémentée. Pour les documents scannés, une étape OCR sera nécessaire.

## Recherche documentaire améliorée — version 0.4.0

La recherche dans les passages indexés est désormais :
- **tolérante aux accents** : par exemple, « démographie » peut retrouver « demographie » ;
- **classée par pertinence** : les passages contenant davantage de termes de la question et l'expression exacte sont favorisés ;
- **filtrable par catégorie** : PND ADEEG, SNDS, RGPH-3, EDAM5, REGED, Rapports INSTAD ou Ali-Sabieh ;
- **traçable** : chaque passage retourné conserve le titre, la catégorie et le numéro de page lorsque disponible ;
- **locale** : aucun service Internet ni API distante n'est utilisé pour l'indexation et la recherche.

La base SQLite ajoute automatiquement un champ de texte normalisé lors de son initialisation. Les anciens passages déjà indexés sont normalisés lors de la mise à niveau de la base ; il n'est donc pas nécessaire de supprimer la base existante. Les nouveaux documents sont indexés avec cette forme normalisée.

La recherche reste lexicale : elle compare les mots présents dans la question et les passages. Elle ne comprend pas encore les synonymes ni le sens implicite comme le ferait un moteur sémantique. Pour une recherche efficace, formule une question avec les mots importants (ex. « population régionale, ménages, répartition par commune »).

## Bibliothèque documentaire locale — version 0.3.0

La bibliothèque permet de classer les documents dans les catégories suivantes :
- PND ADEEG ;
- SNDS ;
- RGPH-3 ;
- EDAM5 ;
- REGED ;
- Rapports INSTAD ;
- Ali-Sabieh ;
- Autres documents.

Pour chaque document, l'utilisateur peut renseigner son année/période, son institution source, ses mots-clés et une description. Les fichiers d'origine ne sont pas déplacés. Le programme extrait le texte des PDF textuels, DOCX et TXT, puis le découpe en passages enregistrés dans SQLite avec le numéro de page lorsque celui-ci est disponible.

Dans le module **Bibliothèque intelligente**, indique le chemin d'un document existant sur ton PC et choisis sa catégorie pour l'indexer. Dans **Assistant documentaire**, importe un fichier ou sélectionne un document déjà catalogué. Les questions sont rapprochées des passages indexés, puis envoyées au modèle GGUF local pour produire une réponse accompagnée des titres et pages disponibles.

### Exemples de demandes

- **INSTAD :** « Résume ce rapport statistique et présente les principales conclusions. »
- **PND ADEEG :** « Extrais les indicateurs de suivi mentionnés dans les passages retrouvés. »
- **Ali-Sabieh :** « Prépare une trame de rapport régional en distinguant les données disponibles et les informations manquantes. »
- **Suivi-évaluation :** « À partir des objectifs et résultats présents dans les documents, propose une première matrice de cadre logique. Signale les indicateurs ou valeurs cibles qui ne sont pas documentés. »

Ces exemples sont des usages de l'assistant documentaire et du générateur de rapports ; ils ne constituent pas un module spécialisé de suivi-évaluation.

### Limites actuelles de la recherche documentaire

La recherche actuelle est une recherche lexicale locale par mots présents dans les passages, et non une recherche sémantique vectorielle. Elle ne nécessite pas Internet. Un document scanné sans couche texte ne peut pas encore être indexé : il faudra ajouter une fonction OCR dans une évolution ultérieure. Les réponses de l'IA restent à vérifier à partir des sources, notamment pour les chiffres et les indicateurs.

## Installation sur Windows 11

Python doit être déjà installé. Depuis le dossier du projet, ouvrez PowerShell :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Ou double-cliquez sur `demarrer.bat`.

L'application s'ouvre dans le navigateur à une adresse locale (généralement `http://localhost:8501`). Elle reste exécutée sur le PC.

## Configurer GPT4All

1. Installer l'application GPT4All ou obtenir un modèle GGUF compatible avec GPT4All.
2. Placer le fichier `.gguf` dans le dossier `models` du projet.
3. Dans la barre latérale de l'application, saisir le nom exact du fichier, par exemple `modele.gguf`.
4. Le code utilise `allow_download=False` : il ne télécharge pas de modèle automatiquement et n'appelle aucune API cloud.

Choisir un modèle quantifié compact (idéalement 3B à 4B, quantification Q4) et n'exécuter qu'un modèle à la fois sur un PC de 8 Go de RAM. Fermer les applications gourmandes si nécessaire. La compatibilité exacte dépend du processeur, de la mémoire disponible et du modèle.

## Dictée et transcription

La transcription est facultative. Après validation de la mémoire disponible, installer :

```powershell
pip install faster-whisper
```

Le module tente d'utiliser le modèle `base` en CPU/int8. Le premier lancement peut nécessiter un téléchargement du modèle. La qualité en somali et en afar n'est pas garantie et doit être évaluée sur des échantillons réels.

## Données locales

- SQLite est créée automatiquement dans `database/app.db`.
- Les documents importés par l'assistant documentaire sont enregistrés dans `data/documents`.
- Les exports sont enregistrés dans `exports`.
- Les modèles locaux sont placés dans `models`.
- Les dossiers personnels ne sont parcourus que lorsque l'utilisateur indique explicitement un chemin dans le module de recherche.
- Le programme n'a pas de fonction de suppression ou de déplacement automatique des originaux.

## État et limites connues

- Le dépôt contient une première intégration logicielle, pas une version certifiée.
- Aucun test n'a encore été exécuté sur le PC Windows 11 cible.
- Les documents PDF scannés nécessitent OCR ; les tableaux Excel et présentations PowerPoint sont repérables par nom mais leur contenu n'est pas encore indexé.
- L'assistant documentaire transmet un extrait limité au modèle pour respecter la mémoire vive ; les très longs documents doivent être traités par morceaux dans une version ultérieure.
- La recherche actuelle est une recherche de fichiers par nom et extension, non une recherche plein texte exhaustive.
- Les formats audio pris en charge dépendent des codecs disponibles sur le système.
- La sécurité locale dépend aussi de la protection du compte Windows et du PC.

## Développement

Le code est organisé dans `modules/`, `services/` et `config/`. Les contributions doivent préserver la priorité au fonctionnement local, la sobriété mémoire et le contrôle de l'utilisateur sur ses fichiers.

---

## Cahier des charges fonctionnel et technique — Version 2.1


## 1. Présentation générale du projet

Djibouti Local AI Studio est une application de bureau légère qui permet d'utiliser des fonctions d'intelligence artificielle directement sur un ordinateur Windows. Le projet vise à fournir un espace de travail simple, en français, pour rédiger, comprendre des documents, organiser une bibliothèque documentaire, produire des rapports, retrouver des fichiers sur l'ordinateur et transformer la parole en texte.

L'application doit privilégier le traitement local des données. Les documents et les conversations de l'utilisateur ne doivent pas être envoyés automatiquement vers un service distant. Une connexion Internet peut être nécessaire au départ pour installer les composants et télécharger les modèles d'intelligence artificielle. Une fois ces éléments installés, les fonctions locales doivent pouvoir être utilisées sans connexion Internet, dans les limites des capacités du matériel.

Le projet sera réalisé progressivement. La priorité est de produire une première version stable, compréhensible et utilisable sur un ordinateur disposant de 8 Go de mémoire vive.

## 2. Public cible et usages

L'application s'adresse notamment aux étudiants, enseignants, agents administratifs, consultants, chercheurs et utilisateurs qui travaillent régulièrement avec des documents numériques.

Les usages attendus comprennent :
- poser des questions et obtenir des explications ;
- rédiger, corriger ou reformuler des textes ;
- comprendre et interroger des documents PDF et Word ;
- classer et retrouver des références documentaires ;
- préparer des rapports et des notes professionnelles ;
- rechercher des fichiers dans les dossiers autorisés de l'ordinateur ;
- dicter des textes et transcrire des réunions ou des notes vocales.

L'interface doit rester accessible à une personne qui ne possède pas de compétences en programmation.

## 3. Périmètre fonctionnel : les six modules

### 3.1. Module 1 — Assistant IA général

L'assistant général permet à l'utilisateur de dialoguer avec un modèle d'intelligence artificielle installé et exécuté localement.

**Fonctions attendues :**
- répondre aux questions générales ;
- expliquer des notions et des procédures ;
- aider à préparer des idées et des plans ;
- rédiger des textes à partir des informations fournies ;
- corriger l'orthographe et la grammaire ;
- reformuler un texte dans un style plus clair ou plus professionnel ;
- résumer un texte fourni ;
- conserver localement l'historique des conversations ;
- permettre de commencer une nouvelle conversation et de retrouver les précédentes.

L'assistant doit signaler les incertitudes. Il ne doit pas présenter une information inventée comme un fait vérifié. Il ne doit pas prétendre effectuer une recherche Internet lorsque l'application fonctionne hors connexion.

### 3.2. Module 2 — Assistant documentaire

Ce module permet d'importer un document et de travailler sur son contenu.

**Formats prioritaires :**
- PDF ;
- Word DOCX ;
- TXT.

**Fonctions attendues :**
- ouvrir ou importer un document choisi par l'utilisateur ;
- extraire son texte ;
- produire un résumé ;
- expliquer les passages difficiles ;
- dégager les idées principales ;
- rechercher un mot, une expression ou un thème ;
- répondre à des questions portant sur le document ;
- extraire des informations utiles ;
- indiquer, lorsque cela est techniquement possible, la page ou le passage qui justifie la réponse.

Les réponses doivent être fondées sur le document fourni. Si le document ne contient pas l'information demandée, l'assistant doit le dire clairement. Il ne doit pas compléter silencieusement les informations absentes avec des suppositions.

Pour les documents longs, le système pourra traiter le contenu par parties afin de limiter l'utilisation de la mémoire vive.

### 3.3. Module 3 — Bibliothèque intelligente

La bibliothèque permet de conserver un catalogue des documents et de retrouver facilement les ressources utilisées.

**Fonctions attendues :**
- enregistrer une référence documentaire ;
- conserver le titre, le type, les mots-clés et le chemin du fichier ;
- ajouter une description ou des notes ;
- classer les références par catégories ;
- rechercher par titre, mot-clé ou contenu indexé ;
- filtrer les résultats ;
- ouvrir le document à la demande de l'utilisateur.

**Règle de protection des fichiers :** les documents restent à leur emplacement d'origine. L'application ne doit pas déplacer, renommer ou supprimer automatiquement les fichiers. L'utilisateur garde le contrôle de ses documents.

La bibliothèque enregistre principalement des références et des informations d'indexation. Elle ne doit pas créer inutilement plusieurs copies des mêmes documents.

### 3.4. Module 4 — Générateur de rapports

Ce module aide l'utilisateur à produire des documents professionnels structurés à partir des informations qu'il fournit.

**Types de documents prévus :**
- rapports professionnels ;
- rapports d'activité ;
- comptes rendus ;
- notes de synthèse ;
- notes administratives ;
- courriers ;
- synthèses documentaires.

**Fonctions attendues :**
- proposer une structure adaptée au type de document ;
- organiser les informations en titres et sous-titres ;
- améliorer la clarté et la présentation ;
- corriger la langue ;
- produire un document modifiable ;
- exporter le résultat en DOCX, PDF ou TXT.

L'application ne doit jamais inventer des noms, des chiffres, des dates, des résultats, des références ou des engagements. Lorsqu'une information essentielle manque, elle doit laisser un emplacement clairement identifiable ou demander à l'utilisateur de la fournir.

### 3.5. Module 5 — Recherche intelligente dans le PC

Ce module permet de retrouver des fichiers dans les dossiers que l'utilisateur a expressément autorisés.

**Formats prioritaires :**
- PDF ;
- Word ;
- Excel ;
- PowerPoint ;
- TXT ;
- images.

**Critères de recherche :**
- nom du fichier ;
- extension ou type ;
- date, lorsque disponible ;
- dossier sélectionné ;
- mots ou expressions présents dans le contenu indexé.

**Résultats attendus :**
- nom du fichier ;
- type ;
- emplacement ou chemin ;
- date disponible ;
- indication utile sur la correspondance ;
- action permettant d'ouvrir le fichier à la demande.

La recherche ne doit pas parcourir sans autorisation l'ensemble de l'ordinateur. L'utilisateur choisit les dossiers accessibles. L'application ne modifie et ne supprime aucun fichier. L'indexation du contenu doit être limitée aux formats pris en charge et aux dossiers autorisés.

### 3.6. Module 6 — Dictée vocale et transcription

Ce module permet de transformer la parole en texte afin de réduire la saisie au clavier.

**Usages prévus :**
- dicter un courrier ;
- dicter une note ;
- enregistrer des idées ou des observations ;
- préparer des notes de réunion ;
- transcrire un enregistrement vocal compatible ;
- corriger et mettre en forme le texte obtenu.

**Fonctions attendues :**
- demander l'autorisation d'utiliser le microphone ;
- démarrer et arrêter un enregistrement ;
- transcrire localement l'audio ;
- afficher le texte obtenu ;
- permettre sa correction ;
- copier ou enregistrer le résultat ;
- exporter en DOCX ou TXT ;
- proposer une lecture audio du texte, si cette fonction légère est disponible.

Le français est la langue prioritaire de la première version. La prise en charge du somali et de l'afar doit être évaluée par des essais réels avant d'être annoncée comme fiable. Un moteur local de transcription tel que Whisper ou une solution légère équivalente pourra être testé. Les performances devront être mesurées sur la machine de référence de 8 Go de RAM.

---

## 4. Architecture technique envisagée

L'architecture doit rester simple, modulaire et adaptée à un ordinateur personnel.

| Composant | Rôle prévu |
|---|---|
| Python | Logique de l'application et coordination des modules |
| GPT4All | Exécution locale d'un modèle de langage compatible |
| Modèle GGUF quantifié | Modèle d'intelligence artificielle local, choisi selon les capacités du PC |
| API locale GPT4All, si nécessaire | Communication entre l'application Python et le moteur local sur le même ordinateur |
| Streamlit | Interface utilisateur locale |
| SQLite | Stockage local des conversations, références et paramètres |
| PyMuPDF | Extraction du texte des PDF |
| python-docx | Lecture et création de documents Word |
| Moteur de transcription local | Conversion de la parole en texte |
| Outils Python de recherche | Parcours contrôlé et indexation des fichiers autorisés |

L'API locale éventuelle de GPT4All ne constitue pas une API cloud payante : elle sert à faire communiquer des composants exécutés sur le même ordinateur. Son adresse, son port et son mode de démarrage devront être vérifiés selon la version installée.

Les composants seront intégrés progressivement. Le choix définitif des versions et des bibliothèques sera fait pendant les phases de développement et de test.

## 5. Interface de l'application

L'interface doit être claire, en français et organisée autour de six entrées principales :
1. Assistant IA général ;
2. Assistant documentaire ;
3. Bibliothèque intelligente ;
4. Générateur de rapports ;
5. Recherche dans le PC ;
6. Dictée vocale et transcription.

Chaque module doit présenter des actions compréhensibles, des messages d'erreur utiles et des indications sur les opérations en cours.

L'application doit notamment prévoir :
- un écran d'accueil ;
- une navigation entre les six modules ;
- des zones de saisie adaptées ;
- des boutons d'importation ou de sélection de fichiers ;
- une zone de résultats lisible ;
- des commandes pour enregistrer, copier ou exporter ;
- un accès aux paramètres essentiels ;
- une indication claire lorsque le modèle local n'est pas démarré ou qu'un composant manque.

L'interface doit éviter les traitements simultanés trop lourds.

## 6. Base de données et organisation des informations

SQLite est retenu pour le stockage local, car il ne nécessite pas l'installation ni l'administration d'un serveur de base de données.

La base sera créée automatiquement par le code Python au premier lancement, par exemple dans le dossier `database/app.db`. L'utilisateur n'aura pas à créer manuellement le fichier ni les tables.

Les informations susceptibles d'être conservées comprennent :
- les conversations et leurs messages ;
- les références de la bibliothèque documentaire ;
- les métadonnées des documents indexés ;
- les préférences de l'utilisateur ;
- l'historique des opérations utiles, selon les besoins retenus.

Les fichiers originaux ne sont pas incorporés systématiquement dans la base. La base conserve notamment leurs références et leurs chemins. Le programme doit gérer proprement les fichiers déplacés ou devenus indisponibles.

## 7. Organisation indicative des dossiers du projet

L'organisation du code doit séparer l'interface, les modules fonctionnels, les services techniques et les données locales.

Structure indicative :

```text
djibouti-local-ai-studio/
├── app.py
├── README.md
├── requirements.txt
├── config/
│   └── settings.py
├── modules/
│   ├── assistant_general/
│   ├── assistant_documentaire/
│   ├── bibliotheque/
│   ├── generateur_rapports/
│   ├── recherche_pc/
│   └── dictee_transcription/
├── services/
│   ├── llm_local.py
│   ├── document_reader.py
│   ├── database.py
│   ├── file_indexer.py
│   └── transcription.py
├── database/
│   └── app.db
├── exports/
├── logs/
├── tests/
└── docs/
    └── cahier-des-charges-v2.1.md
```

Cette structure est indicative. Les dossiers de données générés à l'exécution, les modèles téléchargés et les fichiers exportés devront être séparés du code source lorsque cela est pertinent. Les données personnelles et les modèles volumineux ne doivent pas être publiés par erreur dans le dépôt GitHub.

## 8. Contraintes matérielles

La configuration de référence est un ordinateur Windows 11 disposant de 8 Go de RAM.

Cette contrainte impose :
- de privilégier un modèle de langage compact et quantifié ;
- de ne charger qu'un seul modèle de langage à la fois ;
- de limiter la taille des documents traités simultanément ;
- de traiter les documents volumineux par parties ;
- de limiter les tâches lourdes exécutées en parallèle ;
- de tester la consommation de mémoire de chaque module ;
- de prévoir des messages explicites lorsque la mémoire disponible est insuffisante.

La compatibilité de chaque modèle et moteur de transcription devra être testée sur la machine cible. Le fonctionnement simultané et fluide des six modules ne doit pas être promis avant validation par des essais.

## 9. Fonctionnement hors connexion

L'objectif est de rendre les fonctions principales utilisables localement après installation.

Une connexion Internet peut être nécessaire pour :
- télécharger l'installateur ou les dépendances ;
- télécharger le modèle GGUF et les autres modèles nécessaires ;
- obtenir les mises à jour ;
- consulter la documentation en ligne.

Après cette préparation, les modules locaux doivent fonctionner sans envoyer les documents ou les conversations vers un service cloud.

La recherche Internet en temps réel ne fait pas partie des fonctions garanties hors connexion. L'application doit distinguer clairement les fonctions locales des éventuelles fonctions qui nécessiteraient ultérieurement une connexion.

## 10. Sécurité et protection des données

La confidentialité des données est un principe central du projet.

Exigences :
- traitement local par défaut ;
- aucun envoi automatique de documents vers un serveur externe ;
- accès limité aux dossiers choisis par l'utilisateur ;
- demande d'autorisation avant l'utilisation du microphone ;
- absence de suppression ou de déplacement automatique des fichiers ;
- stockage local des conversations et paramètres ;
- messages clairs avant les opérations sensibles ;
- exclusion des mots de passe, clés et données personnelles des dépôts publics ;
- possibilité pour l'utilisateur de contrôler les fichiers qu'il importe et les dossiers qu'il autorise.

Les journaux techniques ne doivent pas enregistrer inutilement le contenu privé des documents ou des conversations.

## 11. Méthode de développement en neuf phases

Le développement sera progressif afin de réduire les risques et de valider chaque partie avant de passer à la suivante.

1. **Phase 1 — Préparation :** vérifier Windows, Python déjà installé, l'espace disque, la mémoire disponible et les prérequis.
2. **Phase 2 — Socle de l'application :** créer la structure du projet, l'interface de base et la configuration.
3. **Phase 3 — Moteur IA local :** installer et tester GPT4All et un petit modèle compatible avec la machine.
4. **Phase 4 — Assistant général :** réaliser les échanges, l'historique local et les fonctions de rédaction.
5. **Phase 5 — Documents et bibliothèque :** intégrer la lecture PDF/DOCX/TXT, les questions documentaires et le catalogue.
6. **Phase 6 — Générateur de rapports :** créer les modèles de documents et les exports DOCX/PDF/TXT.
7. **Phase 7 — Recherche PC :** mettre en place la sélection des dossiers, l'indexation et la recherche contrôlée.
8. **Phase 8 — Dictée et transcription :** tester le microphone et un moteur local, en priorité pour le français.
9. **Phase 9 — Tests et livraison :** vérifier les six modules, la stabilité, la consommation de mémoire, le mode hors connexion et la documentation.

Chaque phase doit produire un résultat testable. Les modules ne doivent pas être considérés comme terminés avant la validation de leurs critères.

## 12. Critères de validation

La première version sera considérée comme acceptable lorsque les conditions suivantes auront été vérifiées :

- l'application démarre sur Windows 11 dans la configuration de référence ;
- l'assistant général communique avec un modèle local ;
- l'historique des conversations est conservé localement ;
- un PDF, un DOCX et un TXT de test peuvent être importés et lus ;
- l'assistant documentaire répond à partir du contenu fourni et signale les informations absentes ;
- la bibliothèque enregistre et retrouve les références documentaires ;
- le générateur produit des fichiers modifiables dans les formats prévus, selon les bibliothèques disponibles ;
- la recherche PC respecte les dossiers autorisés et n'altère pas les fichiers ;
- la dictée peut être testée avec autorisation du microphone et le résultat corrigé/exporté ;
- les fonctions locales validées restent utilisables sans connexion Internet ;
- les erreurs et limites de mémoire sont signalées sans bloquer silencieusement l'application ;
- aucune API cloud payante n'est obligatoire.

Un procès-verbal ou une fiche de test simple pourra consigner, pour chaque fonction, le test effectué, le résultat obtenu, les anomalies et la décision de validation.

## 13. Risques et mesures de prévention

| Risque | Mesure de prévention |
|---|---|
| Mémoire vive insuffisante | Modèle compact, quantification, un seul modèle chargé à la fois |
| Réponses incorrectes de l'IA | Signaler les incertitudes, demander des sources, vérifier les réponses documentaires |
| Documents trop volumineux | Découpage en passages et traitement progressif |
| Formats de fichiers incompatibles | Limiter les formats annoncés et afficher les erreurs de lecture |
| Transcription imprécise | Tester les moteurs et langues avant validation |
| Fichier déplacé ou supprimé par l'utilisateur | Vérifier le chemin et signaler que le document est indisponible |
| Perte de données locales | Prévoir une méthode de sauvegarde/export de la base |
| Dépendance à Internet | Télécharger préalablement les modèles et dépendances nécessaires |
| Divulgation involontaire de données | Traitement local, autorisations explicites et exclusion des secrets du dépôt |

## 14. Fonctionnalités non incluses dans la première version

Pour conserver une application légère et réaliste sur 8 Go de RAM, les éléments suivants sont exclus du périmètre initial :

- assistant Excel et analyse statistique ;
- suivi-évaluation et gestion de projets ;
- création et gestion d'enquêtes ou de questionnaires ;
- cartographie et intégration QGIS ;
- assistant Copilote Bac ;
- assistant DjibotChat-9ème ;
- automatisation avancée de Windows ;
- planificateur ou organisateur professionnel ;
- déplacement, renommage ou suppression automatique de fichiers ;
- recherche Internet en temps réel garantie ;
- dépendance obligatoire à une API cloud payante.

Une évolution future ne pourra être envisagée qu'après stabilisation et validation de la première version.

## 15. Livrables attendus

Les livrables du projet sont :
1. le code source organisé de Djibouti Local AI Studio ;
2. une interface locale en français ;
3. les six modules fonctionnels, livrés progressivement ;
4. le mécanisme de création automatique de la base SQLite ;
5. le fichier des dépendances du projet ;
6. les instructions d'installation et de démarrage sous Windows 11 ;
7. une documentation utilisateur simple ;
8. les tests et résultats de validation ;
9. les modèles de documents ou exemples nécessaires aux essais ;
10. le présent cahier des charges version 2.1.

Les modèles d'intelligence artificielle volumineux seront téléchargés séparément et ne seront pas intégrés au dépôt GitHub si leur taille ou leur licence ne le permet pas.

## 16. Conditions de réalisation

La réalisation doit respecter les principes suivants :
- développement par étapes et validation régulière ;
- priorité à la simplicité d'utilisation ;
- compatibilité recherchée avec Windows 11 et 8 Go de RAM ;
- réutilisation de Python déjà installé sur l'ordinateur ;
- installation des dépendances uniquement lorsqu'elles deviennent nécessaires ;
- fonctionnement local sans API cloud payante obligatoire ;
- documentation des limites et des prérequis ;
- tests sur la machine cible avant toute annonce de compatibilité complète.

Le choix final des modèles devra tenir compte de leur taille, de leur licence, de leur qualité en français, de leur consommation de mémoire et de leur capacité à fonctionner hors connexion.

## 17. Conclusion

Djibouti Local AI Studio a pour ambition de proposer un assistant documentaire et rédactionnel local, pratique et accessible. La première version se concentre sur six modules complémentaires : assistant IA général, assistant documentaire, bibliothèque intelligente, générateur de rapports, recherche dans le PC et dictée vocale avec transcription.

La réussite du projet repose sur une réalisation progressive, une attention particulière aux limites d'un ordinateur de 8 Go de RAM et une protection stricte des documents de l'utilisateur. La priorité n'est pas de multiplier les fonctionnalités, mais de livrer une application stable, utile, compréhensible et réellement exploitable hors connexion après installation.

---

**Fin du cahier des charges — Version 2.1**  
**Projet : Djibouti Local AI Studio**


---

## Démarrage du projet — Version de développement 0.1.0

### Prérequis
- Windows 11 ;
- Python déjà installé (version 3.10 ou plus récente recommandée) ;
- connexion Internet uniquement pour installer les dépendances lors de la première préparation.

### Installation
Ouvrir un terminal dans le dossier du projet puis exécuter :

```bash
python -m venv .venv
```

Sous Windows, activer l'environnement :

```powershell
.venv\\Scripts\\Activate.ps1
```

Installer les dépendances initiales :

```bash
python -m pip install -r requirements.txt
```

Démarrer l'application :

```bash
python -m streamlit run app.py
```

L'application s'ouvrira dans le navigateur à une adresse locale affichée dans le terminal. La base SQLite sera créée automatiquement au premier démarrage.

### État réel de la version 0.1.0
- [x] Structure initiale du dépôt ;
- [x] Interface Streamlit en français ;
- [x] Navigation entre les six modules ;
- [x] Création automatique de la base SQLite et des tables initiales ;
- [x] Fichiers de démarrage et règles d'exclusion Git ;
- [ ] Connexion du modèle IA local GPT4All ;
- [ ] Lecture et interrogation réelles des PDF, DOCX et TXT ;
- [ ] Gestion complète de la bibliothèque ;
- [ ] Génération et export de rapports ;
- [ ] Recherche dans les dossiers autorisés du PC ;
- [ ] Dictée et transcription locales.

**Important :** les six rubriques sont présentes, mais plusieurs sont encore des écrans de préparation. Aucun modèle IA n'est encore intégré et aucune transcription ni recherche sur le PC n'est activée dans cette version. Les fonctions seront ajoutées et testées progressivement sur l'ordinateur cible de 8 Go de RAM.
