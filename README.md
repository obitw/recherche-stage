# 🌍 Find an Internship Abroad - Automation Workflow

Automatisation complète de la recherche de stage à l'étranger, combinant **n8n**, **Tavily**, **LLM (Mistral/Ollama)** et **MCP**.

![n8n Workflow Preview](https://github.com/n8n-io/n8n/raw/master/assets/n8n-logo.png)

## 🚀 Fonctionnalités Clés

*   **Multi-sources** : Combine Tavily (Recherche Web) et les données de Qualité de Vie (MCP).
*   **IA Hybride** : Workflow compatible **Cloud** (Mistral AI via LangChain) ou **Local On-Premise** (Ollama via Docker).
*   **Scoring Intelligent** : Algorithme de tri personnalisé (`Personal Score`) basé sur la Qualité de vie, la Sécurité et le Climat.
*   **Reporting Automatisé** : Synthèse par IA envoyée sur **Discord** avec fichier **CSV** attaché.

---

## 🛠️ Prérequis

*   [Docker](https://www.docker.com/) & Docker Compose
*   Clé API [Tavily](https://tavily.com/) (Gratuit)
*   Clé API [Mistral AI](https://console.mistral.ai/) (Gratuit)
*   Webhook Discord (pour les notifications)

---

## 🏁 Démarrage Rapide

### 1. Lancer la stack complète
Tout est conteneurisé (n8n, Serveur MCP, Ollama). Lancez simplement :

```bash
docker-compose up -d --build
```

Cela va démarrer :
*   **n8n** : `http://localhost:5678`
*   **MCP Scorer** : `http://localhost:8080`
*   **Ollama** : `http://localhost:11434`

### 2. (Optionnel) Préparer le modèle Local
Si vous souhaitez utiliser l'option **Ollama Local** au lieu de Mistral Cloud :

```bash
docker exec ollama ollama pull llama3.2:1b
```

### 3. Importer le Workflow
1.  Ouvrez n8n : [http://localhost:5678](http://localhost:5678)
2.  Allez dans **Add workflow** > **Import from File**.
3.  Sélectionnez le fichier `recherche-stage.json` présent dans ce dossier.

---

## ⚙️ Configuration

Une fois le workflow importé, configurez vos "Credentials" dans n8n :

1.  **Tavily API** : Créez un credential "Tavily" avec votre clé.
2.  **Mistral Cloud** : Créez un credential "Mistral" avec votre clé.
3.  **Discord Webhook** : Remplacez l'URL du Webhook dans le nœud **Discord**.

---

## 🏆 Astuces & Bonus

*   **Scoring Personnalisé** : Le workflow calcule un score unique pour chaque offre :
    ```text
    Score = (QualityOfLife * 0.5) + (Safety * 0.3) + (Climate * 0.2)
    ```
*   **Filtrage** : Seules les offres avec un score > 100 sont retenues.

---

*Projet réalisé dans le cadre du cours GenAI Labs.*
