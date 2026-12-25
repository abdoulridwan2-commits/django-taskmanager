
# Importer les outils nécessaires de Django REST Framework.
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

# Importer notre modèle Task.
from .models import Task

# Importer notre sérialiseur.
from .serializers import TaskSerializer

# Importer notre permission personnalisée.
from .permissions import IsTaskOwner


class TaskViewSet(viewsets.ModelViewSet):

    # Définir le sérialiseur utilisé pour les tâches.
    serializer_class = TaskSerializer

    # Exiger une connexion et vérifier la propriété des tâches.
    permission_classes = [IsAuthenticated, IsTaskOwner]

    def get_queryset(self):

        # Récupérer uniquement les tâches de l'utilisateur connecté.
        queryset = Task.objects.filter(owner=self.request.user)

        # Récupérer le paramètre completed dans l'URL.
        completed = self.request.query_params.get('completed')

        # Si le paramètre vaut true, afficher les tâches terminées.
        if completed == 'true':
            queryset = queryset.filter(completed=True)

        # Si le paramètre vaut false, afficher les tâches non terminées.
        elif completed == 'false':
            queryset = queryset.filter(completed=False)

        # Retourner les tâches correspondant aux conditions.
        return queryset

    def create(self, request, *args, **kwargs):

        # Vérifier et valider les données reçues.
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():

            # Enregistrer la tâche en associant son propriétaire.
            serializer.save(owner=request.user)

            return Response(
                {
                    "message": "Tâche créée avec succès !",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        # Retourner les erreurs si les données sont invalides.
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
