
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Task


class TaskAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        self.client.force_authenticate(user=self.user)

    # Test 1 : créer une tâche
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

    # Test 2 : afficher ses propres tâches
    def test_list_tasks(self):
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # Test 3 : empêcher l'accès aux tâches des autres utilisateurs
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

    # Test 4 : modifier une tâche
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

    # Test 5 : supprimer une tâche
    def test_delete_task(self):
        task = Task.objects.create(
            title='Tâche à supprimer',
            description='Cette tâche sera supprimée',
            owner=self.user
        )

        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)

    # Test 6 : empêcher un utilisateur de modifier la tâche d'un autre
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

    # Test 7 : empêcher un utilisateur de supprimer la tâche d'un autre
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

        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    # Test 8 : empêcher un visiteur non connecté de consulter les tâches
    def test_unauthenticated_user_cannot_list_tasks(self):
        self.client.force_authenticate(user=None)

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # Test 9 : empêcher un visiteur non connecté de créer une tâche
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

    # Test 10 : empêcher un visiteur non connecté de modifier une tâche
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
