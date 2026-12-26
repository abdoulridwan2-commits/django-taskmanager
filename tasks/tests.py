
# Importer le modèle User pour créer des utilisateurs de test.
from django.contrib.auth.models import User

# Importer APITestCase pour simuler les requêtes vers notre API.
from rest_framework.test import APITestCase

# Importer les codes HTTP pour vérifier les réponses du serveur.
from rest_framework import status

# Importer timedelta pour calculer des dates futures ou passées.
from datetime import timedelta

# Importer timezone pour récupérer la date locale actuelle.
from django.utils import timezone

# Importer notre modèle Task.
from .models import Task


# Cette classe regroupe tous les tests de notre API.
class TaskAPITestCase(APITestCase):

    # Préparer un utilisateur connecté avant chaque test.
    def setUp(self):
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        self.client.force_authenticate(user=self.user)

    # TEST 1 : vérifier qu'un utilisateur peut créer une tâche.
    def test_create_task(self):
        data = {
            'title': 'Apprendre les tests Django',
            'description': 'Comprendre les tests automatisés',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().owner, self.user)

    # TEST 2 : vérifier qu'un utilisateur peut consulter ses tâches.
    def test_list_tasks(self):
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # TEST 3 : empêcher un utilisateur de voir les tâches des autres.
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
        self.assertEqual(len(response.data), 0)

    # TEST 4 : vérifier qu'un utilisateur peut modifier sa tâche.
    def test_update_task(self):
        task = Task.objects.create(
            title='Ancien titre',
            description='Ancienne description',
            owner=self.user
        )

        data = {
            'title': 'Nouveau titre'
        }

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Nouveau titre')

    # TEST 5 : vérifier qu'un utilisateur peut supprimer sa tâche.
    def test_delete_task(self):
        task = Task.objects.create(
            title='Tâche à supprimer',
            description='Cette tâche sera supprimée',
            owner=self.user
        )

        response = self.client.delete(f'/api/tasks/{task.id}/')

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 6 : empêcher un utilisateur de modifier la tâche d'un autre.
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

        data = {
            'title': 'Titre modifié illégalement'
        }

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        task.refresh_from_db()
        self.assertEqual(task.title, 'Tâche privée')

    # TEST 7 : empêcher un utilisateur de supprimer la tâche d'un autre.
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

        response = self.client.post('/api/tasks/', data, format='json')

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

        data = {
            'title': 'Titre modifié sans autorisation'
        }

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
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

    # TEST 12 : empêcher la création d'une tâche avec un titre vide.
    def test_create_task_with_empty_title(self):
        data = {
            'title': '   ',
            'description': 'Tester la validation du titre',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 13 : vérifier le nettoyage des espaces autour du titre.
    def test_create_task_with_spaces_in_title(self):
        data = {
            'title': '   Apprendre Django   ',
            'description': 'Tester le nettoyage automatique',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.title, 'Apprendre Django')

    # TEST 14 : empêcher une description composée uniquement d'espaces.
    def test_create_task_with_spaces_only_description(self):
        data = {
            'title': 'Apprendre Django',
            'description': '     ',
            'completed': False
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 15 : empêcher la création d'une tâche avec une date passée.
    def test_create_task_with_past_due_date(self):
        past_date = timezone.localdate() - timedelta(days=1)

        data = {
            'title': 'Tâche avec date passée',
            'due_date': str(past_date)
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)

    # TEST 16 : accepter la création d'une tâche avec une date future.
    def test_create_task_with_future_due_date(self):
        future_date = timezone.localdate() + timedelta(days=1)

        data = {
            'title': 'Tâche avec date future',
            'due_date': str(future_date)
        }

        response = self.client.post('/api/tasks/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.due_date, future_date)

    # TEST 17 : accepter la modification avec une date future.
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

    # TEST 18 : refuser la modification avec une date passée.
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
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], completed_task.id)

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
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], incomplete_task.id)

    # TEST 21 : sans filtre, afficher toutes les tâches de l'utilisateur.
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
        self.assertEqual(len(response.data), 2)

    # TEST 22 : créer une tâche avec une priorité faible.
    def test_create_task_with_low_priority(self):
        data = {
            'title': 'Tâche de priorité faible',
            'priority': 'low'
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.priority, 'low')
        self.assertEqual(response.data['data']['priority'], 'low')

    # TEST 23 : créer une tâche avec une priorité moyenne.
    def test_create_task_with_medium_priority(self):
        data = {
            'title': 'Tâche de priorité moyenne',
            'priority': 'medium'
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.priority, 'medium')
        self.assertEqual(response.data['data']['priority'], 'medium')

    # TEST 24 : créer une tâche avec une priorité élevée.
    def test_create_task_with_high_priority(self):
        data = {
            'title': 'Tâche de priorité élevée',
            'priority': 'high'
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        task = Task.objects.get()
        self.assertEqual(task.priority, 'high')
        self.assertEqual(response.data['data']['priority'], 'high')

    # TEST 25 : refuser une priorité qui n'existe pas.
    def test_create_task_with_invalid_priority(self):
        data = {
            'title': 'Tâche avec priorité invalide',
            'priority': 'urgent'
        }

        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)
