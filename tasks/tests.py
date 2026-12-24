
# Importation du modèle User pour créer des utilisateurs de test.
from django.contrib.auth.models import User

# Outils de test pour simuler les requêtes envoyées à notre API.
from rest_framework.test import APITestCase

# Codes de réponse HTTP.
from rest_framework import status

# Importation du modèle Task.
from .models import Task


# Classe contenant tous les tests de notre API.
class TaskAPITestCase(APITestCase):

    # Cette méthode prépare les données avant chaque test.
    def setUp(self):

        # Création d'un utilisateur de test.
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        # Simulation de la connexion de cet utilisateur.
        self.client.force_authenticate(user=self.user)

    # TEST 1 : vérifier la création d'une tâche.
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

    # TEST 2 : vérifier l'affichage de ses propres tâches.
    def test_list_tasks(self):
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # TEST 3 : empêcher de voir les tâches des autres utilisateurs.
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

    # TEST 4 : vérifier la modification d'une tâche.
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

    # TEST 5 : vérifier la suppression d'une tâche.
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

    # TEST 6 : empêcher la modification de la tâche d'un autre utilisateur.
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

    # TEST 7 : empêcher la suppression de la tâche d'un autre utilisateur.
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

        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    # TEST 12 : empêcher la création d'une tâche avec un titre vide.
    def test_create_task_with_empty_title(self):

        # Données envoyées avec un titre composé uniquement d'espaces.
        data = {
            'title': '   ',
            'description': 'Tester la validation du titre',
            'completed': False
        }

        # On tente de créer la tâche.
        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        # On attend une erreur 400 : les données ne sont pas valides.
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # On vérifie qu'aucune tâche n'a été enregistrée.
        self.assertEqual(Task.objects.count(), 0)
