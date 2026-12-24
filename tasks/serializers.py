
# serializers permet de transformer les objets Django en données JSON
# et de vérifier les données reçues par notre API.
from rest_framework import serializers

# On importe notre modèle Task.
from .models import Task


# Cette classe définit comment les tâches sont converties
# et validées lorsqu'elles passent par notre API.
class TaskSerializer(serializers.ModelSerializer):

    # Cette classe indique au Serializer quel modèle utiliser
    # et quels champs doivent être exposés dans l'API.
    class Meta:
        model = Task

        # '__all__' signifie que tous les champs du modèle
        # sont inclus dans le Serializer.
        fields = '__all__'

        # L'utilisateur ne peut pas choisir lui-même le propriétaire.
        # Le propriétaire est automatiquement défini dans views.py.
        read_only_fields = ('owner',)

    # validate_title() est une méthode spéciale de DRF.
    # Elle est appelée automatiquement pour vérifier le champ title.
    def validate_title(self, value):

        # strip() supprime les espaces placés au début et à la fin.
        # On vérifie ainsi qu'un titre ne contient pas uniquement des espaces.
        if not value.strip():

            # ValidationError arrête la validation et renvoie
            # un message d'erreur à l'utilisateur de l'API.
            raise serializers.ValidationError(
                "Le titre de la tâche ne peut pas être vide."
            )

        # Si le titre est valide, on retourne sa version nettoyée.
        return value.strip()
