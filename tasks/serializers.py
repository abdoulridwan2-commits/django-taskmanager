
# Importer les outils de sérialisation de Django REST Framework.
from rest_framework import serializers

# Importer notre modèle Task.
from .models import Task


# Transformer les objets Task en données JSON
# et valider les données reçues par notre API.
class TaskSerializer(serializers.ModelSerializer):

    # Garder les espaces reçus pour pouvoir les contrôler nous-mêmes.
    # Une description réellement vide reste autorisée.
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        trim_whitespace=False
    )

    class Meta:
        # Indiquer le modèle utilisé par ce serializer.
        model = Task

        # Exposer tous les champs du modèle.
        fields = '__all__'

        # L'utilisateur ne peut pas choisir lui-même son propriétaire.
        read_only_fields = ('owner',)

    # Validation personnalisée du titre.
    def validate_title(self, value):

        # Refuser un titre composé uniquement d'espaces.
        if not value.strip():
            raise serializers.ValidationError(
                "Le titre de la tâche ne peut pas être vide."
            )

        # Supprimer les espaces inutiles autour du titre.
        return value.strip()

    # Validation personnalisée de la description.
    def validate_description(self, value):

        # Refuser une description composée uniquement d'espaces.
        if value and not value.strip():
            raise serializers.ValidationError(
                "La description ne peut pas contenir uniquement des espaces."
            )

        # Autoriser une description réellement vide.
        if not value:
            return value

        # Nettoyer les espaces au début et à la fin.
        return value.strip()
