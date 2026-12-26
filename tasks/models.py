
from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):

    # Les différents niveaux de priorité disponibles.
    class Priority(models.TextChoices):
        LOW = 'low', 'Faible'
        MEDIUM = 'medium', 'Moyenne'
        HIGH = 'high', 'Élevée'

    # Titre de la tâche.
    title = models.CharField(max_length=200)

    # Description facultative.
    description = models.TextField(blank=True)

    # Indique si la tâche est terminée.
    completed = models.BooleanField(default=False)

    # Niveau de priorité de la tâche.
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )

    # Date de création automatique.
    created_at = models.DateTimeField(auto_now_add=True)

    # Date limite facultative.
    due_date = models.DateField(null=True, blank=True)

    # Propriétaire de la tâche.
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks'
    )

    # Représentation lisible d'une tâche.
    def __str__(self):
        return self.title
