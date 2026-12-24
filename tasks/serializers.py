
# Importer les outils de sérialisation de Django REST Framework.
from rest_framework import serializers

# Importer notre modèle Task.
from .models import Task


class TaskSerializer(serializers.ModelSerializer):

    # Conserver les espaces reçus pour contrôler nous-mêmes la description.
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        trim_whitespace=False
    )

    class Meta:
        # Modèle utilisé par le serializer.
        model = Task

        # Exposer tous les champs du modèle.
        fields = '__all__'

        # Le propriétaire est défini automatiquement dans views.py.
        read_only_fields = ('owner',)

    # Valider le titre individuellement.
    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Le titre de la tâche ne peut pas être vide."
            )

        return value.strip()

    # Valider la description individuellement.
    def validate_description(self, value):
        if value and not value.strip():
            raise serializers.ValidationError(
                "La description ne peut pas contenir uniquement des espaces."
            )

        if not value:
            return value

        return value.strip()

    # Valider plusieurs champs ensemble.
    def validate(self, data):

        # Récupérer la date limite si elle est fournie.
        due_date = data.get('due_date')

        # La date limite est facultative.
        # Si elle n'est pas fournie, aucune erreur n'est déclenchée.
        if due_date is None:
            return data

        # Retourner les données validées.
        return data
