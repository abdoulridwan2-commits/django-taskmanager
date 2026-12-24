
# Importer les outils nécessaires pour créer des modèles Django.
from django.db import models

# Importer le modèle User pour associer chaque tâche à un utilisateur.
from django.contrib.auth.models import User


# Notre modèle représente une tâche dans l'application.
class Task(models.Model):

    # Titre de la tâche : maximum 200 caractères.
    title = models.CharField(max_length=200)

    # Description facultative de la tâche.
    description = models.TextField(blank=True)

    # Indique si la tâche est terminée.
    # Par défaut, une nouvelle tâche n'est pas terminée.
    completed = models.BooleanField(default=False)

    # Date de création automatique de la tâche.
    created_at = models.DateTimeField(auto_now_add=True)

    # Date limite facultative.
    # null=True autorise une valeur NULL dans la base de données.
    # blank=True autorise l'absence de date dans les formulaires et l'API.
    due_date = models.DateField(null=True, blank=True)

    # Associer chaque tâche à son propriétaire.
    # Si l'utilisateur est supprimé, ses tâches le sont également.
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks'
    )

    # Afficher le titre lorsqu'on représente une tâche sous forme de texte.
    def __str__(self):
        return self.title
