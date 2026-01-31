# GenAi labs: find an internship abroad

1. Contexte 

L'année prochaine vous allez effectuer un stage à l'étranger. Je suis passé par là, c'est la galère pour trouver. Et entre nous, les autres profs ont pas forcément le temps de vous aider. 

C'est pourquoi nous allons construire un workflow d'automatisation de recherche de stage.
C'est parti, go trouver le meilleur stage possible.
Et croyez-moi c'est pas si compliqué ;)

C'est parti pour y aller par étape !

![Go interns picture](https://media4.giphy.com/media/v1.Y2lkPTc5MGI3NjExNWFmZjN5NzFjeDVoN2U1aXZzbWZ0NzFtemg3N3BvbDBjbWNsYjV1ZCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/vIhsNx26iHyTJlQBCp/giphy.gif)

--- 


## Partie 1: Deployer le MCP Server de scoring de ville

Tout d'abord il s'agirait de trouver une ville sympa pour faire le stage ! Je vous propose
de mettre en pratique l'intro sur MCP pour avoir un serveur qui nous aide à trouver la meilleure ville.

> 📚 **Ressources** : [Documentation officielle MCP](https://modelcontextprotocol.io/) | [Exemples de serveurs MCP](https://github.com/modelcontextprotocol/servers)

Il faudrait donc avoir un scoring par ville ou chercher les stages.
Ca tombe bien, des chercheurs ont fait un papier de recherche sur le sujet !

### 1. Chercher le score d'une ville

Vous allez mettre en place un serveur MCP dans la techno de votre choix. 

Implémenter  la méthode `find_city_score`.
Cette fonction prend en paramètre d'entrée le nom de la ville. Vous pouvez utiliser le tableau de scoring des villes (page 6) du papier de [recherche suivant](https://www.sciencedirect.com/science/article/pii/S0264275117305905/pdfft?md5=54f28fb03cc9dd868b3ce2013b962c81&pid=1-s2.0-S0264275117305905-main.pdf) ou utiliser la méthode de votre choix.   
Point bonus si c'est pertinent et que vous justifiez votre raisonnement.

### 2. Retourner la liste des villes et leur scores

Maintenant vous allez implémenter la méthode `list_cities` pour lister l'ensemble des villes avec leur score associé. Utilisez un paramètre pour limiter le nombre de résultats retournés.

---
## Partie 2: Création du workflow de recherche de stage

**Objectif**: Construire un workflow automatisé qui combine recherche web et IA pour trouver et analyser des offres de stage pertinentes.

**Principe**: Vous allez générer automatiquement des recherches en croisant villes et technologies, puis utiliser l'IA pour extraire les informations importantes. Cette partie se fait en autonomie - à vous de prendre les bonnes décisions !


### Prérequis

✅ Votre serveur MCP de la Partie 1 doit être fonctionnel (lancé via CLI ou déployé)  
✅ Créer un compte gratuit sur [Tavily](https://www.tavily.com/) et récupérer votre clé API  
✅ Installer et lancer [n8n](https://docs.n8n.io/hosting/) localement (ou utiliser n8n cloud)  
✅ Avoir accès à un LLM de votre choix. Possibilité d'obtenir une clé API gratuite avec [Google Gemini](https://ai.google.dev/) ou [Mistral AI](https://console.mistral.ai/)

---

### Vue d'ensemble du workflow

Voici le schéma du workflow à construire :

```mermaid
graph TD
    A[1. Code JS: Générer combinaisons<br/>Villes × Technologies] --> B[2. Tavily Search API<br/>Rechercher offres de stage]
    B --> C[3. Récupérer résultats<br/>Top 5 par recherche]
    C --> D[4. Appel MCP Server<br/>Scorer les villes]
    D --> D1[5. Filtrage personnalisé<br/>Critères de votre choix]
    D1 --> E[6. LLM: Extraction d'infos<br/>Date, salaire, compétences, etc.]
    E --> G[7. LLM: Résumé court<br/>Description entreprise/offre]
    G --> H[8. Export CSV<br/>Sauvegarde des résultats]
    H --> I[9. LLM: Synthèse finale<br/>Résumé global]
    I --> J[10. Notification<br/>Email/Slack/Discord]
```

> 📁 **Workflow de base** : Un fichier JSON de workflow n8n de démarrage est disponible dans le repository pour vous aider à commencer : `workflow-base.json`

> ⚠️ **Gestion des erreurs** : La gestion des cas d'erreurs (API qui échoue, rate limiting, données manquantes, villes non trouvées, etc.) fait partie du travail et doit être réalisée en autonomie. Réfléchissez aux cas limites et implémentez des solutions adaptées.

---

### Étape 1: Générer les combinaisons de recherche

**Objectif**: Créer toutes les combinaisons possibles entre villes et technologies.

1. Ouvrez n8n et créez un nouveau workflow
2. Ajoutez un nœud **"Code"** (JavaScript)
3. Collez le code suivant :

```js
// Génère toutes les combinaisons ville × technologie

const cities = [
  {"city": "Berlin"},
  {"city": "New York"},
  {"city": "Barcelona"},
]

const technologies = [
  {"technology": "crypto"},
  {"technology": "devops"},
  {"technology": "cybersecurity"},
  {"technology": "iot"}
]

const combinations = cities.flatMap(cityObj => {
  return technologies.map(techObj => ({
    city: cityObj.city,
    technology: techObj.technology
  }));
});

return combinations;
```

**💡 À réfléchir**: Combien de recherches allez-vous générer ? N'hésitez pas à ajouter ou retirer des villes/technologies selon vos intérêts.

---

### Étape 2: Lancer les recherches avec Tavily

**Objectif**: Pour chaque combinaison, effectuer une recherche web d'offres de stage.

1. Ajoutez un nœud **"Tavily"** après le nœud Code
2. Consultez la [documentation Tavily](https://docs.tavily.com/docs/tavily-api/rest_api) pour comprendre comment faire une requête
3. Configurez votre requête pour :
   - Utiliser l'API Tavily Search
   - Passer la ville, la technologie et le mot-clé dans la requête
   - Limiter à **n résultats** par recherche

Pensez à construire une requête du type : `"internship [technology] in [city]"` ou `"company in [technology] [city]"`.

Testez votre workflow jusqu'ici. Vous devriez voir des résultats de recherche avec URLs et descriptions.

---

### Étape 3: Intégrer le scoring de villes avec votre serveur MCP

**Objectif**: Enrichir chaque résultat avec le score de la ville provenant de votre serveur MCP.

1. Ajoutez un nœud qui appelle votre serveur MCP
2. Utilisez la fonction `find_city_score` que vous avez créée en Partie 1
3. Ajoutez le score de la ville à chaque résultat de stage

Axe de questionnement: Comment gérer les villes qui ne sont pas dans le dataset de scoring ? Faut-il leur attribuer un score par défaut ?

---

### Étape 4: Extraction intelligente avec un LLM

**Objectif**: Utiliser un LLM pour extraire automatiquement les informations clés de chaque offre.

1. Ajoutez un nœud **"OpenAI"** ou autre LLM de votre choix
2. Créez un prompt qui demande au LLM d'extraire les informations que vous jugerez pertinentes. Par exemple: Date limite de candidature, rémunération (si mentionnée); nom de l'entreprise, ...


**💡 Conseil**: Demandez au LLM de retourner un JSON structuré pour faciliter le traitement.

---

### Étape 5: Génération de résumés

**Objectif**: Créer une description courte et lisible pour chaque offre.

1. Ajoutez un autre nœud LLM
2. Demandez-lui de générer un résumé en 2-3 phrases maximum


---

### Étape 6: Filtrage personnalisé

**Objectif**: Implémenter vos propres critères de sélection.

**À vous de décider** ! Ajoutez un nœud de filtrage pour garder uniquement les offres qui vous intéressent vraiment. Quelques idées :
- Exclure les stages non rémunérés
- Ne garder que les villes avec un score minimum
- Filtrer par durée de stage
- Autres critères de votre choix

---

### Étape 7: Export des résultats

**Objectif**: Sauvegarder tous les résultats dans un format exploitable.

1. Ajoutez un nœud d'export (CSV, Google Sheets, ou autre)
2. Organisez vos colonnes de manière claire
3. Assurez-vous que toutes les informations importantes sont présentes


---

### Étape 8: Synthèse finale avec LLM

**Objectif**: Générer un rapport récapitulatif de toutes les offres trouvées.

1. Ajoutez un nœud LLM qui prend TOUS les résultats filtrés
2. Demandez-lui de créer un rapport synthétique :
   - Nombre total d'offres pertinentes trouvées
   - Top 3 des offres recommandées avec justification
   - Statistiques : villes les plus représentées, fourchette de salaires, etc.

---

### Étape 9: Notification finale

**Objectif**: Être alerté quand le workflow est terminé.

Ajoutez un nœud de notification au choix qui résume les offre et le lien vers le fichier exporté


<!-- ### ✅ Checklist finale

Avant de rendre votre travail, vérifiez que :
- [ ] Le workflow génère bien toutes les combinaisons
- [ ] Les recherches Tavily retournent des résultats pertinents
- [ ] Le scoring MCP fonctionne et enrichit les données
- [ ] L'extraction LLM récupère les bonnes informations
- [ ] Le filtrage élimine les offres non pertinentes
- [ ] Le CSV est bien formaté et exploitable
- [ ] La notification finale est reçue
- [ ] Vous avez exporté le workflow n8n (fichier JSON) -->

---

### Etape Bonus: Implémenter un workflow automatisé pour récupérer de la données

Cette étape est bonus et vous permet d'avoir plus de valeurs dynamiques.
Par exemple, vous pourriez implémenter un algorithme/automatisation pour récupérer les mots clés de manière automatisé selon la méthode de votre choix (techno à la mode sur GitHub, comptabilisation d'articles Medium en ce moment sur le sujet, ...)
Libre à vous d'affiner une partie du workflow selon ce qui manque

### Livrables pour cette partie

Dans votre rapport PDF, incluez :
1. **Capture d'écran** de votre workflow n8n complet
2. **Exemple de résultats** : 5-10 offres extraites avec toutes les infos
3. **Votre fichier CSV** exporté (ou screenshot)
4. **Le fichier JSON** de votre workflow n8n (à inclure dans votre repo Git).   
5. **La méthode de scoring (Bonus)**
   - Quels ont été vos choix de scoring et Pourquoi
   - Est-ce que la méthode fonctionne comme attendu ? Si non, pourquoi ?  
6. **Implémenter une autre automatisation (Bonus)**
   - Qu'est-ce que vous avez décidé d'automatiser et pourquoi ?
   - Comment ? (captures d'écran + textes)
7. **Analyse critique** :
   - Quelles difficultés avez-vous rencontrées ?
   - Quels critères de filtrage avez-vous choisis et pourquoi ?
   - Le workflow vous a-t-il effectivement aidé ? Pourquoi et quels sont les axes d'améliorations ?

---


## Rendu final


Créer un repository qui contient:
- Le code du serveur MCP
- Le JSON du workflow N8N utilisé
- Les sources utilisés dans le rapport (fichier CSV, capture d'écran, schémas, ...)
- Le rapport en PDF

Remplir le [form](https://forms.gle/4LmNT87EVMpxstLL7) avec vos informations, dernier délai le 31/01/2026 à 23h42 max.

---
