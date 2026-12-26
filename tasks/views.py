
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Task
from .serializers import TaskSerializer
from .permissions import IsTaskOwner


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskOwner]

    def get_queryset(self):
        # Récupérer uniquement les tâches de l'utilisateur connecté
        queryset = Task.objects.filter(owner=self.request.user)

        # Filtrer selon l'état de la tâche
        completed = self.request.query_params.get('completed')

        if completed == 'true':
            queryset = queryset.filter(completed=True)
        elif completed == 'false':
            queryset = queryset.filter(completed=False)

        # Filtrer selon la priorité
        priority = self.request.query_params.get('priority')

        if priority in ['low', 'medium', 'high']:
            queryset = queryset.filter(priority=priority)

        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            serializer.save(owner=request.user)

            return Response(
                {
                    "message": "Tâche créée avec succès !",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
