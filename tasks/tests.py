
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

    # setUp() est exécutée avant chaque test.
    # Elle prépare un utilisateur connecté pour nos tests.
    def setUp(self):

        # Créer un utilisateur dans la base de données temporaire.
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        # Simuler la connexion de cet utilisateur.
        self.client.force_authenticate(user=self.user)

    # TEST 1 : vérifier qu'un utilisateur peut créer une tâche.
    def test_create_task(self):
        data = {
            'title': 'Apprendre les tests Django',
            'description': 'Comprendre les tests automatisés',
            'completed': False
        }

        # Envoyer une requête POST pour créer la tâche.
        response = self.client.post('/api/tasks/', data)

        # Vérifier que le serveur confirme la création avec le code 201.
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Vérifier qu'une tâche existe dans la base.
        self.assertEqual(Task.objects.count(), 1)

        # Vérifier que la tâche appartient à notre utilisateur.
        self.assertEqual(Task.objects.first().owner, self.user)

    # TEST 2 : vérifier qu'un utilisateur peut consulter ses tâches.
    def test_list_tasks(self):
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        # Envoyer une requête GET pour récupérer les tâches.
        response = self.client.get('/api/tasks/')

        # Vérifier que la requête a réussi.
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Vérifier que l'API retourne une tâche.
        self.assertEqual(len(response.data), 1)

    # TEST 3 : empêcher un utilisateur de voir les tâches des autres.
    def test_user_cannot_see_other_users_tasks(self):

        # Créer un deuxième utilisateur.
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        # Créer une tâche appartenant au deuxième utilisateur.
        Task.objects.create(
            title='Tâche privée',
            description='Appartient à un autre utilisateur',
            owner=other_user
        )

        # Notre utilisateur demande la liste de ses tâches.
        response = self.client.get('/api/tasks/')

        # La requête est acceptée, mais aucune tâche ne doit être visible.
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    # TEST 4 : vérifier qu'un utilisateur peut modifier sa tâche.
    def test_update_task(self):
        task = Task.objects.create(
            title='Ancien titre',
            description='Ancienne description',
            owner=self.user
        )

        # Définir le nouveau titre.
        data = {
            'title': 'Nouveau titre'
        }

        # PATCH permet de modifier certains champs sans tout remplacer.
        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        # Vérifier que la modification a réussi.
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Recharger la tâche depuis la base de données.
        task.refresh_from_db()

        # Vérifier que le nouveau titre est enregistré.
        self.assertEqual(task.title, 'Nouveau titre')

    # TEST 5 : vérifier qu'un utilisateur peut supprimer sa tâche.
    def test_delete_task(self):
        task = Task.objects.create(
            title='Tâche à supprimer',
            description='Cette tâche sera supprimée',
            owner=self.user
        )

        # Envoyer une requête DELETE.
        response = self.client.delete(f'/api/tasks/{task.id}/')

        # Le code 204 confirme la suppression.
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # Vérifier qu'il ne reste aucune tâche.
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

        # La tâche n'est pas accessible à cet utilisateur.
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

        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Vérifier que la tâche existe toujours.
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

        # 400 signifie que les données envoyées sont invalides.
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Aucune tâche ne doit être enregistrée.
        self.assertEqual(Task.objects.count(), 0)

    # TEST 13 : vérifier le nettoyage des espaces autour du titre.
    def test_create_task_with_spaces_in_title(self):

        # On envoie un titre avec des espaces au début et à la fin.
        data = {
            'title': '   Apprendre Django   ',
            'description': 'Tester le nettoyage automatique',
            'completed': False
        }

        # Envoyer les données à l'API pour créer la tâche.
        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        # Vérifier que la création est acceptée.
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Récupérer la tâche créée dans la base de données.
        task = Task.objects.get()

        # Vérifier que les espaces ont été supprimés.
        self.assertEqual(task.title, 'Apprendre Django')

    # TEST 14 : empêcher une description composée uniquement d'espaces.
    def test_create_task_with_spaces_only_description(self):

        # On prépare une tâche dont la description contient uniquement
        # des espaces.
        data = {
            'title': 'Apprendre Django',
            'description': '     ',
            'completed': False
        }

        # Envoyer les données à l'API.
        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        # Vérifier que l'API refuse les données avec le code HTTP 400.
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        # Vérifier qu'aucune tâche n'a été enregistrée.
        self.assertEqual(Task.objects.count(), 0)

    # TEST 15 : empêcher la création d'une tâche avec une date passée.
    def test_create_task_with_past_due_date(self):

        # Calculer une date située un jour avant aujourd'hui.
        past_date = timezone.localdate() - timedelta(days=1)

        data = {
            'title': 'Tâche avec date passée',
            'due_date': str(past_date)
        }

        # Envoyer la demande de création à l'API.
        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        # La date passée doit être refusée.
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        # Vérifier qu'aucune tâche n'a été créée.
        self.assertEqual(Task.objects.count(), 0)

    # TEST 16 : accepter la création d'une tâche avec une date future.
    def test_create_task_with_future_due_date(self):

        # Calculer une date située un jour après aujourd'hui.
        future_date = timezone.localdate() + timedelta(days=1)

        data = {
            'title': 'Tâche avec date future',
            'due_date': str(future_date)
        }

        # Envoyer la demande de création.
        response = self.client.post(
            '/api/tasks/',
            data,
            format='json'
        )

        # Vérifier que la création est acceptée.
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        # Vérifier que la date a bien été enregistrée.
        task = Task.objects.get()
        self.assertEqual(task.due_date, future_date)

    # TEST 17 : accepter la modification avec une date future.
    def test_update_task_with_future_due_date(self):

        # Créer une tâche qui n'a pas encore de date limite.
        task = Task.objects.create(
            title='Tâche à modifier',
            owner=self.user
        )

        # Calculer une date située cinq jours dans le futur.
        future_date = timezone.localdate() + timedelta(days=5)

        # Modifier uniquement la date limite avec PATCH.
        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'due_date': str(future_date)},
            format='json'
        )

        # Vérifier que la modification a réussi.
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        # Recharger la tâche depuis la base de données.
        task.refresh_from_db()

        # Vérifier que la nouvelle date est enregistrée.
        self.assertEqual(task.due_date, future_date)

    # TEST 18 : refuser la modification avec une date passée.
    def test_update_task_with_past_due_date(self):

        # Créer une tâche sans date limite.
        task = Task.objects.create(
            title='Tâche à modifier',
            owner=self.user
        )

        # Calculer une date située un jour dans le passé.
        past_date = timezone.localdate() - timedelta(days=1)

        # Essayer de modifier la date limite.
        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            {'due_date': str(past_date)},
            format='json'
        )

        # Vérifier que l'API refuse cette modification.
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        # Recharger la tâche pour vérifier son état réel.
        task.refresh_from_db()

        # La date doit toujours être vide : la modification a été refusée.
        self.assertIsNone(task.due_date)
