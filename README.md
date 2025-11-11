# 🧰 ToolBlousa 1.0.1 — Modern Edition

**ToolBlousa** est une application Python moderne permettant de **gérer, exécuter et organiser facilement des scripts Python personnalisés** dans une interface graphique élégante et modulaire.
Elle est pensée pour les développeurs, bidouilleurs et passionnés d’automatisation souhaitant centraliser leurs petits outils maison dans un même environnement.

---

## 🚀 Fonctionnalités principales

✅ **Interface graphique moderne (PySide6)**

> Navigation fluide entre Accueil, Ajout d’outil, Liste des outils et Paramètres.

✅ **Ajout & exécution d’outils Python**

> Ajoute ton code directement dans l’app ou importe un fichier `.py`.

✅ **Détection automatique des dépendances**

> Analyse le code pour détecter les modules requis et propose de les installer.

✅ **Terminal intégré**

> Affiche en direct la sortie de tes scripts Python (stdout/stderr).

✅ **Système de thèmes personnalisables**

> Choisis entre plusieurs thèmes : `system`, `violet`, `blue`, `dark`, `light`.

✅ **Persistance locale**

> Tes outils et paramètres sont sauvegardés dans un dossier dédié (`~/.toolblousa`).

✅ **Mode administrateur & autostart**

> Active le mode Admin ou le lancement automatique au démarrage.

---

## 🖼️ Aperçu

```
┌────────────────────────────┐   ┌────────────────────────────┐
│        TOOLBLOUSA          │   │     Mes outils (.py)       │
│  > Accueil                 │   │  > Ajouter un outil        │
│  > Ajouter un outil        │   │  > Importer un .py         │
│  > Mes outils              │   │  > Exécuter / Modifier     │
│  > Paramètres              │   │  > Supprimer facilement    │
└────────────────────────────┘   └────────────────────────────┘
```

---

## ⚙️ Installation

### 1. Cloner le projet

```bash
git clone https://github.com/<ton-utilisateur>/ToolBlousa.git
cd ToolBlousa
```

### 2. Créer un environnement virtuel (optionnel mais recommandé)

```bash
python -m venv venv
source venv/bin/activate    # sous Linux / macOS
venv\Scripts\activate       # sous Windows
```

### 3. Installer les dépendances

```bash
pip install PySide6
```

### 4. Lancer l’application

```bash
python toolblousa.py
```

---

## 🧩 Arborescence du projet

```
ToolBlousa/
│
├── toolblousa.py          # Fichier principal
├── README.md              # Ce fichier 😎
└── ~/.toolblousa/         # Dossier utilisateur (config + outils)
    ├── config.json
    └── tools.json
```

---

## 🛠️ Technologies utilisées

* **Python 3.9+**
* **PySide6** (Qt pour Python)
* **JSON** pour la configuration persistante
* **Subprocess** pour l’exécution des outils
* **AST** pour l’analyse des dépendances

---

## 🧑‍💻 Développement

ToolBlousa est conçu pour être **modulaire** :
Tu peux facilement modifier les thèmes, ajouter des onglets, ou même brancher un système d’extensions.

### Exemple de thème personnalisé :

```python
"green": {
    "bg": "#001a00",
    "fg": "#aaffaa",
    "sidebar": "#004d00",
    "btn_bg": "#00cc00",
    "btn_fg": "#fff",
    "terminal": "#001000"
}
```

---

## 💾 Données enregistrées

Les fichiers sont stockés dans :
📁 **Windows / Linux / macOS**

```
~/.toolblousa/config.json
~/.toolblousa/tools.json
```

* `config.json` → paramètres (thème, police, mode admin, etc.)
* `tools.json` → liste des outils enregistrés

---

## ⚠️ Notes importantes

* ToolBlousa **exécute directement du code Python** : n’importe quel script ajouté doit être sûr.
* Les dépendances manquantes sont installées avec **pip** automatiquement si accepté.
* Certaines fonctions (ex : mode admin, autostart) peuvent nécessiter des droits élevés selon le système.

---

## ❤️ Remerciements

Merci à tous ceux qui testent et utilisent **ToolBlousa** !
C’est un projet expérimental né pour **simplifier la vie des développeurs Python** tout en restant léger et personnalisable.

> *“Un outil, une fenêtre, une idée.”* — *Blousa Dev Team*

---

## 📜 Licence

Ce projet est distribué sous licence **MIT**.
Tu es libre de l’utiliser, le modifier et le partager tant que la licence d’origine est incluse.

---
