
from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        # Indique le modèle Django utilisé par ce serializer.
        model = Task

        # Expose tous les champs du modèle dans l'API.
        fields = '__all__'

        # Empêche un utilisateur de choisir lui-même le propriétaire.
        read_only_fields = ('owner',)

    def validate_title(self, value):
        # Refuse un titre composé uniquement d'espaces.
        if not value.strip():
            raise serializers.ValidationError(
                "Le titre de la tâche ne peut pas être vide."
            )

        # Supprime les espaces inutiles autour du titre.
        return value.strip()

    def validate_description(self, value):
        # Une description vide est autorisée.
        # En revanche, une description composée uniquement d'espaces
        # n'apporte aucune information : on la refuse.
        if value and not value.strip():
            raise serializers.ValidationError(
                "La description ne peut pas contenir uniquement des espaces."
            )

        # Nettoie les espaces au début et à la fin.
        return value.strip()
