
# Django TaskManager API

Une API REST de gestion de tâches développée avec Django et Django REST Framework.

Ce projet permet aux utilisateurs de créer, consulter, modifier et supprimer leurs tâches personnelles à travers une API sécurisée par authentification.

## Fonctionnalités

- Création de tâches.
- Consultation de la liste des tâches.
- Modification des tâches.
- Suppression des tâches.
- Association automatique des tâches à leur propriétaire.
- Authentification par token.
- Protection des endpoints.
- Isolation des données entre utilisateurs.
- Permissions personnalisées.
- Tests automatisés de l'API.

## Technologies utilisées

- Python
- Django
- Django REST Framework
- SQLite
- Git et GitHub
- PowerShell
- VS Code

## Structure du projet

```text
Django-TaskManager/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── permissions.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
|   |__ pagination.py
│
├── manage.py
├── db.sqlite3
└── README.md
```

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/abdoulridwan2-commits/Django-TaskManager.git
cd Django-TaskManager
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
```

### 3. Activer l'environnement virtuel

Sous Windows PowerShell :

```powershell
.\venv\Scripts\Activate
```

### 4. Installer les dépendances

```bash
pip install django djangorestframework
```

### 5. Appliquer les migrations

```bash
python manage.py migrate
```

### 6. Démarrer le serveur

```bash
python manage.py runserver 8001
```

L'API sera accessible à l'adresse :

http://127.0.0.1:8001/

## Endpoints de l'API

| Méthode | Endpoint | Description |
|---|---|---|
| POST | `/api-token-auth/` | Obtenir un token |
| GET | `/api/tasks/` | Lister ses tâches |
| POST | `/api/tasks/` | Créer une tâche |
| GET | `/api/tasks/<id>/` | Consulter une tâche |
| PUT | `/api/tasks/<id>/` | Modifier une tâche |
| PATCH | `/api/tasks/<id>/` | Modifier partiellement une tâche |
| DELETE | `/api/tasks/<id>/` | Supprimer une tâche |

## Authentification

L'API utilise l'authentification par token.

Pour obtenir un token, envoyer une requête POST à :

`/api-token-auth/`

Avec les informations suivantes :

```json
{
    "username": "votre_nom_utilisateur",
    "password": "votre_mot_de_passe"
}
```

Pour accéder aux endpoints protégés, ajouter l'en-tête HTTP :

```text
Authorization: Token votre_token
```

Chaque utilisateur peut uniquement consulter et gérer ses propres tâches.

## Tests automatisés

Pour exécuter les tests :

```bash
python manage.py test tasks
```

Les tests actuels vérifient :

- La création d'une tâche.
- La consultation des tâches.
- L'isolation des tâches entre utilisateurs.

## Objectif pédagogique

Ce projet est réalisé dans le cadre de mon apprentissage pratique de Django et Django REST Framework.

Il me permet de développer mes compétences en conception d'API REST, gestion des utilisateurs, authentification, permissions et tests automatisés.

## Auteur

**Abdoulaye Ridwan**

Développeur web autodidacte | Python | Django | React.js

GitHub : [abdoulridwan2-commits](https://github.com/abdoulridwan2-commits)
