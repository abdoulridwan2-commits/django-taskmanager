
# Importer le modèle User pour créer des utilisateurs de test.
from django.contrib.auth.models import User

# Simuler les requêtes vers notre API.
from rest_framework.test import APITestCase

# Codes HTTP pour vérifier les réponses.
from rest_framework import status

# Calculer des dates futures ou passées.
from datetime import timedelta

# Récupérer la date locale actuelle.
from django.utils import timezone

# Importer notre modèle Task.
from .models import Task


class TaskAPITestCase(APITestCase):

    # Préparer un utilisateur connecté avant chaque test.
    def setUp(self):
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        self.client.force_authenticate(user=self.user)

    # TEST 1 : créer une tâche.
    def test_create_task(self):
        data = {
            'title': 'Apprendre les tests Django',
            'description': 'Comprendre les tests automatisés',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().owner, self.user)

    # TEST 2 : consulter ses tâches.
    def test_list_tasks(self):
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    # TEST 3 : ne pas voir les tâches des autres.
    def test_user_cannot_see_other_users_tasks(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        Task.objects.create(
            title='Tâche privée',
            description='Appartient à un autre utilisateur',
            owner=other_user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 0)

    # TEST 4 : modifier sa tâche.
    def test_update_task(self):
        task = Task.objects.create(
            title='Ancien titre',
            description='Ancienne description',
            owner=self.user
        )

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'title': 'Nouveau titre'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Nouveau titre')

    # TEST 5 : supprimer sa tâche.
    def test_delete_task(self):
        task = Task.objects.create(
            title='Tâche à supprimer',
            description='Cette tâche sera supprimée',
            owner=self.user
        )

        response = self.client.delete(f'/api/tasks/{task.id}/')

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 6 : ne pas modifier la tâche d'un autre utilisateur.
    def test_user_cannot_update_other_users_task(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        task = Task.objects.create(
            title='Tâche privée',
            description='Cette tâche appartient à un autre utilisateur',
            owner=other_user
        )

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'title': 'Titre modifié illégalement'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Tâche privée')

    # TEST 7 : ne pas supprimer la tâche d'un autre utilisateur.
    def test_user_cannot_delete_other_users_task(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        task = Task.objects.create(
            title='Tâche privée',
            description='Cette tâche appartient à un autre utilisateur',
            owner=other_user
        )

        response = self.client.delete(f'/api/tasks/{task.id}/')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    # TEST 8 : empêcher un visiteur de consulter les tâches.
    def test_unauthenticated_user_cannot_list_tasks(self):
        self.client.force_authenticate(user=None)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # TEST 9 : empêcher un visiteur de créer une tâche.
    def test_unauthenticated_user_cannot_create_task(self):
        self.client.force_authenticate(user=None)

        data = {
            'title': 'Tâche créée sans connexion',
            'description': 'Cette création doit être refusée',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 10 : empêcher un visiteur de modifier une tâche.
    def test_unauthenticated_user_cannot_update_task(self):
        task = Task.objects.create(
            title='Tâche originale',
            description='Cette tâche ne doit pas être modifiée',
            owner=self.user
        )

        self.client.force_authenticate(user=None)

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'title': 'Titre modifié sans autorisation'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Tâche originale')

    # TEST 11 : empêcher un visiteur de supprimer une tâche.
    def test_unauthenticated_user_cannot_delete_task(self):
        task = Task.objects.create(
            title='Tâche à protéger',
            description='Un visiteur ne doit pas pouvoir la supprimer',
            owner=self.user
        )

        self.client.force_authenticate(user=None)

        response = self.client.delete(f'/api/tasks/{task.id}/')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    # TEST 12 : refuser un titre vide.
    def test_create_task_with_empty_title(self):
        data = {
            'title': '   ',
            'description': 'Tester la validation du titre',
            'completed': False
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 13 : supprimer les espaces autour du titre.
    def test_create_task_with_spaces_in_title(self):
        data = {
            'title': '   Apprendre Django   ',
            'description': 'Tester le nettoyage automatique',
            'completed': False
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.title, 'Apprendre Django')

    # TEST 14 : refuser une description composée uniquement d'espaces.
    def test_create_task_with_spaces_only_description(self):
        data = {
            'title': 'Apprendre Django',
            'description': '     ',
            'completed': False
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 15 : refuser une date passée.
    def test_create_task_with_past_due_date(self):
        past_date = timezone.localdate() - timedelta(days=1)

        data = {
            'title': 'Tâche avec date passée',
            'due_date': str(past_date)
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 16 : accepter une date future.
    def test_create_task_with_future_due_date(self):
        future_date = timezone.localdate() + timedelta(days=1)

        data = {
            'title': 'Tâche avec date future',
            'due_date': str(future_date)
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.due_date, future_date)

    # TEST 17 : modifier une tâche avec une date future.
    def test_update_task_with_future_due_date(self):
        task = Task.objects.create(
            title='Tâche à modifier',
            owner=self.user
        )

        future_date = timezone.localdate() + timedelta(days=5)

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'due_date': str(future_date)},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task.refresh_from_db()
        self.assertEqual(task.due_date, future_date)

    # TEST 18 : refuser une modification avec une date passée.
    def test_update_task_with_past_due_date(self):
        task = Task.objects.create(
            title='Tâche à modifier',
            owner=self.user
        )

        past_date = timezone.localdate() - timedelta(days=1)

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'due_date': str(past_date)},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        task.refresh_from_db()
        self.assertIsNone(task.due_date)

    # TEST 19 : afficher uniquement les tâches terminées.
    def test_filter_completed_tasks(self):
        completed_task = Task.objects.create(
            title='Tâche terminée',
            completed=True,
            owner=self.user
        )

        Task.objects.create(
            title='Tâche en cours',
            completed=False,
            owner=self.user
        )

        response = self.client.get('/api/tasks/?completed=true')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], completed_task.id)

    # TEST 20 : afficher uniquement les tâches non terminées.
    def test_filter_incomplete_tasks(self):
        incomplete_task = Task.objects.create(
            title='Tâche en cours',
            completed=False,
            owner=self.user
        )

        Task.objects.create(
            title='Tâche terminée',
            completed=True,
            owner=self.user
        )

        response = self.client.get('/api/tasks/?completed=false')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], incomplete_task.id)

    # TEST 21 : afficher toutes les tâches sans filtre.
    def test_list_all_tasks_without_filter(self):
        Task.objects.create(
            title='Tâche terminée',
            completed=True,
            owner=self.user
        )

        Task.objects.create(
            title='Tâche en cours',
            completed=False,
            owner=self.user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    # TEST 22 : créer une tâche avec une priorité faible.
    def test_create_task_with_low_priority(self):
        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Tâche faible',
                'priority': 'low'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['priority'], 'low')

    # TEST 23 : créer une tâche avec une priorité moyenne.
    def test_create_task_with_medium_priority(self):
        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Tâche moyenne',
                'priority': 'medium'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['priority'], 'medium')

    # TEST 24 : créer une tâche avec une priorité élevée.
    def test_create_task_with_high_priority(self):
        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Tâche urgente',
                'priority': 'high'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['priority'], 'high')

    # TEST 25 : refuser une priorité qui n'existe pas.
    def test_create_task_with_invalid_priority(self):
        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Tâche invalide',
                'priority': 'urgent'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 26 : filtrer les tâches de priorité élevée.
    def test_filter_tasks_by_high_priority(self):
        high_task = Task.objects.create(
            title='Tâche urgente',
            priority='high',
            owner=self.user
        )

        Task.objects.create(
            title='Tâche normale',
            priority='medium',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?priority=high')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], high_task.id)
        self.assertEqual(response.data['results'][0]['priority'], 'high')

    # TEST 27 : filtrer les tâches de priorité moyenne.
    def test_filter_tasks_by_medium_priority(self):
        medium_task = Task.objects.create(
            title='Tâche moyenne',
            priority='medium',
            owner=self.user
        )

        Task.objects.create(
            title='Tâche élevée',
            priority='high',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?priority=medium')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], medium_task.id)
        self.assertEqual(response.data['results'][0]['priority'], 'medium')

    # TEST 28 : filtrer les tâches de priorité faible.
    def test_filter_tasks_by_low_priority(self):
        low_task = Task.objects.create(
            title='Tâche faible',
            priority='low',
            owner=self.user
        )

        Task.objects.create(
            title='Tâche élevée',
            priority='high',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?priority=low')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], low_task.id)
        self.assertEqual(response.data['results'][0]['priority'], 'low')

    # TEST 29 : trier les tâches par date de création.
    def test_order_tasks_by_creation_date(self):
        old_task = Task.objects.create(
            title='Ancienne tâche',
            owner=self.user
        )

        new_task = Task.objects.create(
            title='Nouvelle tâche',
            owner=self.user
        )

        Task.objects.filter(id=old_task.id).update(
            created_at=timezone.now() - timedelta(days=2)
        )

        Task.objects.filter(id=new_task.id).update(
            created_at=timezone.now()
        )

        response = self.client.get('/api/tasks/?ordering=created_at')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task_ids = [task['id'] for task in response.data['results']]

        self.assertEqual(task_ids, [old_task.id, new_task.id])

    # TEST 30 : trier les tâches par date limite.
    def test_order_tasks_by_due_date(self):
        later_task = Task.objects.create(
            title='Tâche avec date éloignée',
            due_date=timezone.localdate() + timedelta(days=10),
            owner=self.user
        )

        earlier_task = Task.objects.create(
            title='Tâche avec date proche',
            due_date=timezone.localdate() + timedelta(days=2),
            owner=self.user
        )

        response = self.client.get('/api/tasks/?ordering=due_date')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task_ids = [task['id'] for task in response.data['results']]

        self.assertEqual(task_ids, [earlier_task.id, later_task.id])

    # TEST 31 : trier les tâches par ordre alphabétique.
    def test_order_tasks_by_title(self):
        Task.objects.create(
            title='Zèbre',
            owner=self.user
        )

        Task.objects.create(
            title='Apprendre Django',
            owner=self.user
        )

        Task.objects.create(
            title='Comprendre Python',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?ordering=title')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        titles = [task['title'] for task in response.data['results']]

        self.assertEqual(
            titles,
            ['Apprendre Django', 'Comprendre Python', 'Zèbre']
        )

    # TEST 32 : trier les priorités de faible à élevée.
    def test_order_tasks_by_priority_ascending(self):
        high_task = Task.objects.create(
            title='Tâche urgente',
            priority='high',
            owner=self.user
        )

        medium_task = Task.objects.create(
            title='Tâche moyenne',
            priority='medium',
            owner=self.user
        )

        low_task = Task.objects.create(
            title='Tâche faible',
            priority='low',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?ordering=priority')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task_ids = [task['id'] for task in response.data['results']]

        self.assertEqual(
            task_ids,
            [low_task.id, medium_task.id, high_task.id]
        )

    # TEST 33 : trier les priorités d'élevée à faible.
    def test_order_tasks_by_priority_descending(self):
        low_task = Task.objects.create(
            title='Tâche faible',
            priority='low',
            owner=self.user
        )

        medium_task = Task.objects.create(
            title='Tâche moyenne',
            priority='medium',
            owner=self.user
        )

        high_task = Task.objects.create(
            title='Tâche urgente',
            priority='high',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?ordering=-priority')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task_ids = [task['id'] for task in response.data['results']]

        self.assertEqual(
            task_ids,
            [high_task.id, medium_task.id, low_task.id]
        )

    # TEST 34 : combiner le filtrage et le tri.
    def test_combine_priority_filter_and_ordering(self):
        high_task = Task.objects.create(
            title='Tâche urgente',
            priority='high',
            completed=False,
            owner=self.user
        )

        Task.objects.create(
            title='Tâche moyenne',
            priority='medium',
            completed=False,
            owner=self.user
        )

        Task.objects.create(
            title='Tâche terminée',
            priority='high',
            completed=True,
            owner=self.user
        )

        response = self.client.get(
            '/api/tasks/?completed=false&priority=high&ordering=-created_at'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], high_task.id)
        self.assertEqual(response.data['results'][0]['priority'], 'high')

    # TEST 35 : vérifier que la première page contient 5 tâches.
    def test_pagination_first_page_contains_five_tasks(self):
        for number in range(7):
            Task.objects.create(
                title=f'Tâche {number}',
                owner=self.user
            )

        response = self.client.get('/api/tasks/?page=1')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 7)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['next'])
        self.assertIsNone(response.data['previous'])

    # TEST 36 : vérifier que la deuxième page contient les tâches restantes.
    def test_pagination_second_page_contains_remaining_tasks(self):
        for number in range(7):
            Task.objects.create(
                title=f'Tâche {number}',
                owner=self.user
            )

        response = self.client.get('/api/tasks/?page=2')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 7)
        self.assertEqual(len(response.data['results']), 2)
        self.assertIsNone(response.data['next'])
        self.assertIsNotNone(response.data['previous'])

    # TEST 37 : vérifier que la pagination respecte les utilisateurs.
    def test_pagination_only_returns_current_user_tasks(self):
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        for number in range(6):
            Task.objects.create(
                title=f'Ma tâche {number}',
                owner=self.user
            )

        Task.objects.create(
            title='Tâche d’un autre utilisateur',
            owner=other_user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 6)
        self.assertEqual(len(response.data['results']), 5)

        for task in response.data['results']:
            self.assertNotEqual(task['title'], 'Tâche d’un autre utilisateur')

    # TEST 38 : refuser une page qui n'existe pas.
    def test_pagination_invalid_page(self):
        Task.objects.create(
            title='Ma seule tâche',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?page=2')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    # TEST 39 : rechercher une tâche par son titre.
    def test_search_tasks_by_title(self):
        task = Task.objects.create(
            title='Apprendre Django REST',
            description='Créer une API',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?search=Django')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['id'], task.id)

    # TEST 40 : rechercher une tâche par sa description.
    def test_search_tasks_by_description(self):
        task = Task.objects.create(
            title='Mon projet',
            description='Continuer le développement Django',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?search=Continuer')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['id'], task.id)

    # TEST 41 : vérifier une recherche sans résultat.
    def test_search_tasks_without_result(self):
        Task.objects.create(
            title='Apprendre Python',
            description='Développer avec Python',
            owner=self.user
        )

        response = self.client.get('/api/tasks/?search=JavaScript')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(len(response.data['results']), 0)

    # TEST 42 : combiner recherche et priorité.
    def test_search_tasks_with_priority_filter(self):
        high_task = Task.objects.create(
            title='Apprendre Django',
            description='Projet API',
            priority='high',
            owner=self.user
        )

        Task.objects.create(
            title='Apprendre Django',
            description='Autre projet',
            priority='low',
            owner=self.user
        )

        response = self.client.get(
            '/api/tasks/?search=Django&priority=high'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['id'], high_task.id)

    # TEST 43 : combiner recherche et statut.
    def test_search_tasks_with_completed_filter(self):
        incomplete_task = Task.objects.create(
            title='Apprendre Django',
            completed=False,
            owner=self.user
        )

        Task.objects.create(
            title='Apprendre Django',
            completed=True,
            owner=self.user
        )

        response = self.client.get(
            '/api/tasks/?search=Django&completed=false'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['id'],
            incomplete_task.id
        )

    # TEST 44 : ne pas rechercher dans les tâches des autres utilisateurs.
    def test_search_does_not_return_other_users_tasks(self):
        other_user = User.objects.create_user(
            username='searchuser',
            password='password123'
        )

        Task.objects.create(
            title='Apprendre Django',
            description='Tâche privée',
            owner=other_user
        )

        response = self.client.get('/api/tasks/?search=Django')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(len(response.data['results']), 0)

class TaskStatisticsTests(APITestCase):

    def setUp(self):
        # Création de deux utilisateurs
        self.user = User.objects.create_user(
            username="statsuser",
            password="test12345"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="test12345"
        )

        # Authentification du premier utilisateur
        self.client.force_authenticate(user=self.user)

        # Création des tâches du premier utilisateur
        Task.objects.create(
            title="Tâche terminée",
            completed=True,
            priority="high",
            owner=self.user
        )

        Task.objects.create(
            title="Tâche non terminée",
            completed=False,
            priority="medium",
            owner=self.user
        )

        # Création d'une tâche appartenant à un autre utilisateur
        Task.objects.create(
            title="Tâche autre utilisateur",
            completed=True,
            priority="low",
            owner=self.other_user
        )

    def test_statistics_counts_tasks(self):
        response = self.client.get("/api/tasks/stats/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_tasks"], 2)
        self.assertEqual(response.data["completed_tasks"], 1)
        self.assertEqual(response.data["incomplete_tasks"], 1)

    def test_statistics_counts_priorities(self):
        response = self.client.get("/api/tasks/stats/")

        self.assertEqual(response.data["tasks_by_priority"]["high"], 1)
        self.assertEqual(response.data["tasks_by_priority"]["medium"], 1)
        self.assertEqual(response.data["tasks_by_priority"]["low"], 0)

    def test_statistics_calculates_progress(self):
        response = self.client.get("/api/tasks/stats/")

        self.assertEqual(response.data["progress_percentage"], 50.0)

    def test_statistics_excludes_other_users_tasks(self):
        response = self.client.get("/api/tasks/stats/")

        self.assertEqual(response.data["total_tasks"], 2)

    def test_statistics_with_no_tasks(self):
        new_user = User.objects.create_user(
            username="emptyuser",
            password="test12345"
        )

        self.client.force_authenticate(user=new_user)

        response = self.client.get("/api/tasks/stats/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_tasks"], 0)
        self.assertEqual(response.data["completed_tasks"], 0)
        self.assertEqual(response.data["progress_percentage"], 0)