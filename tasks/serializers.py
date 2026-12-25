
# Importer les outils de sérialisation de Django REST Framework.
from rest_framework import serializers

# Importer la date locale de Django.
from django.utils import timezone

# Importer notre modèle Task.
from .models import Task


class TaskSerializer(serializers.ModelSerializer):

    # Conserver les espaces pour effectuer notre propre validation.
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

    # Valider plusieurs champs et règles ensemble.
    def validate(self, data):

        # Récupérer la date limite.
        due_date = data.get('due_date')

        # Récupérer la date actuelle selon le fuseau horaire de Django.
        today = timezone.localdate()

        # Refuser une date limite antérieure à aujourd'hui.
        if due_date and due_date < today:
            raise serializers.ValidationError({
                'due_date': "La date limite ne peut pas être dans le passé."
            })

        # Retourner les données si toutes les validations passent.
        return data
