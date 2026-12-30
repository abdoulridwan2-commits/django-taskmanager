
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter
from rest_framework.decorators import action

from django.db.models import Case, When, Value, IntegerField, Count, Q

from .models import Task
from .serializers import TaskSerializer
from .permissions import IsTaskOwner
from .pagination import TaskPagination


class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer
    pagination_class = TaskPagination
    permission_classes = [IsAuthenticated, IsTaskOwner]

    # Activer la recherche
    filter_backends = [SearchFilter]
    search_fields = ['title', 'description']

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

        # Récupérer le paramètre de tri
        ordering = self.request.query_params.get('ordering')

        # Définir les tris autorisés
        allowed_orderings = [
            'created_at',
            '-created_at',
            'due_date',
            '-due_date',
            'title',
            '-title',
            'priority',
            '-priority'
        ]

        # Tri personnalisé par priorité
        if ordering in ['priority', '-priority']:

            queryset = queryset.annotate(
                priority_order=Case(
                    When(priority='low', then=Value(1)),
                    When(priority='medium', then=Value(2)),
                    When(priority='high', then=Value(3)),
                    output_field=IntegerField()
                )
            )

            if ordering == 'priority':
                queryset = queryset.order_by('priority_order', 'id')
            else:
                queryset = queryset.order_by('-priority_order', '-id')

        # Tri classique pour les autres champs
        elif ordering in allowed_orderings:
            queryset = queryset.order_by(ordering, 'id')

        # Tri par défaut
        else:
            queryset = queryset.order_by('-created_at', '-id')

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

    # STATISTIQUES DES TÂCHES
    @action(detail=False, methods=['get'], url_path='stats')
    def statistics(self, request):

        # Récupérer toutes les tâches de l'utilisateur connecté
        tasks = Task.objects.filter(owner=request.user)

        # Calculer les statistiques principales
        total = tasks.count()

        completed = tasks.filter(completed=True).count()

        incomplete = tasks.filter(completed=False).count()

        # Calculer le nombre de tâches pour chaque priorité
        priorities = tasks.aggregate(
            low=Count('id', filter=Q(priority='low')),
            medium=Count('id', filter=Q(priority='medium')),
            high=Count('id', filter=Q(priority='high'))
        )

        # Calculer le pourcentage de progression
        progress = round((completed / total) * 100, 2) if total > 0 else 0

        # Construire la réponse JSON
        data = {
            'total_tasks': total,
            'completed_tasks': completed,
            'incomplete_tasks': incomplete,
            'progress_percentage': progress,
            'tasks_by_priority': {
                'low': priorities['low'],
                'medium': priorities['medium'],
                'high': priorities['high']
            }
        }

        return Response(data, status=status.HTTP_200_OK)
