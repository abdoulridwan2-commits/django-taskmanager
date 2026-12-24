
# On importe le modèle User pour créer des utilisateurs de test.
from django.contrib.auth.models import User

# APITestCase permet de tester les API Django REST Framework.
class_import_placeholder = None
from rest_framework.test import APITestCase

# status contient les codes HTTP : 200, 201, 401, 404, 204, etc.
from rest_framework import status

# On importe notre modèle Task pour créer et vérifier les tâches.
from .models import Task


# Cette classe regroupe tous les tests de notre API des tâches.
class TaskAPITestCase(APITestCase):

    # setUp() est exécutée automatiquement avant chaque test.
    # Elle prépare un utilisateur qui sera connecté par défaut.
    def setUp(self):

        # On crée un utilisateur de test dans la base de données temporaire.
        self.user = User.objects.create_user(
            username='bilali',
            password='password123'
        )

        # On simule la connexion de cet utilisateur.
        # Les requêtes suivantes seront donc authentifiées,
        # sauf si un test retire volontairement cette authentification.
        self.client.force_authenticate(user=self.user)

    # TEST 1 : vérifier qu'un utilisateur peut créer une tâche.
    def test_create_task(self):

        # Données envoyées à l'API pour créer une tâche.
        data = {
            'title': 'Apprendre les tests Django',
            'description': 'Comprendre les tests automatisés',
            'completed': False
        }

        # POST envoie les données à l'endpoint de création.
        response = self.client.post('/api/tasks/', data)

        # On vérifie que le serveur a répondu 201 : création réussie.
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # On vérifie qu'une seule tâche a été créée dans la base.
        self.assertEqual(Task.objects.count(), 1)

        # On vérifie que la tâche appartient bien à l'utilisateur connecté.
        self.assertEqual(Task.objects.first().owner, self.user)

    # TEST 2 : vérifier qu'un utilisateur peut consulter ses propres tâches.
    def test_list_tasks(self):

        # On crée directement une tâche appartenant à notre utilisateur.
        Task.objects.create(
            title='Ma tâche personnelle',
            description='Une tâche de test',
            owner=self.user
        )

        # GET demande à l'API la liste des tâches.
        response = self.client.get('/api/tasks/')

        # 200 signifie que la requête a réussi.
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # On vérifie que l'API retourne une tâche.
        self.assertEqual(len(response.data), 1)

    # TEST 3 : vérifier qu'un utilisateur ne voit pas les tâches des autres.
    def test_user_cannot_see_other_users_tasks(self):

        # On crée un deuxième utilisateur différent du premier.
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        # On crée une tâche appartenant au deuxième utilisateur.
        Task.objects.create(
            title='Tâche privée',
            description='Appartient à un autre utilisateur',
            owner=other_user
        )

        # Notre premier utilisateur demande la liste de ses tâches.
        response = self.client.get('/api/tasks/')

        # La requête réussit, mais aucune tâche ne doit être visible.
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    # TEST 4 : vérifier qu'un utilisateur peut modifier sa tâche.
    def test_update_task(self):

        # On crée une tâche avec un ancien titre.
        task = Task.objects.create(
            title='Ancien titre',
            description='Ancienne description',
            owner=self.user
        )

        # Voici le nouveau titre que nous voulons enregistrer.
        data = {
            'title': 'Nouveau titre'
        }

        # PATCH permet de modifier seulement certains champs.
        # format='json' indique que les données sont envoyées en JSON.
        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        # 200 signifie que la modification a réussi.
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # refresh_from_db() recharge la tâche depuis la base de données.
        task.refresh_from_db()

        # On vérifie que le nouveau titre est bien enregistré.
        self.assertEqual(task.title, 'Nouveau titre')

    # TEST 5 : vérifier qu'un utilisateur peut supprimer sa tâche.
    def test_delete_task(self):

        # On crée une tâche qui sera supprimée pendant le test.
        task = Task.objects.create(
            title='Tâche à supprimer',
            description='Cette tâche sera supprimée',
            owner=self.user
        )

        # DELETE demande à l'API de supprimer cette tâche.
        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        # 204 signifie que la suppression a réussi sans contenu retourné.
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # On vérifie que la tâche n'existe plus dans la base.
        self.assertEqual(Task.objects.count(), 0)

    # TEST 6 : empêcher un utilisateur de modifier la tâche d'un autre.
    def test_user_cannot_update_other_users_task(self):

        # On crée un deuxième utilisateur.
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        # La tâche appartient au deuxième utilisateur.
        task = Task.objects.create(
            title='Tâche privée',
            description='Cette tâche appartient à un autre utilisateur',
            owner=other_user
        )

        # Notre utilisateur tente de changer le titre de cette tâche.
        data = {
            'title': 'Titre modifié illégalement'
        }

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        # 404 signifie que la tâche n'est pas accessible à cet utilisateur.
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # On recharge la tâche pour vérifier qu'elle n'a pas été modifiée.
        task.refresh_from_db()

        # Le titre doit toujours être l'ancien.
        self.assertEqual(task.title, 'Tâche privée')

    # TEST 7 : empêcher un utilisateur de supprimer la tâche d'un autre.
    def test_user_cannot_delete_other_users_task(self):

        # On crée un deuxième utilisateur.
        other_user = User.objects.create_user(
            username='otheruser',
            password='password123'
        )

        # On crée une tâche qui lui appartient.
        task = Task.objects.create(
            title='Tâche privée',
            description='Cette tâche appartient à un autre utilisateur',
            owner=other_user
        )

        # Notre utilisateur tente de supprimer cette tâche.
        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        # L'API doit refuser l'accès à cette tâche.
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # On vérifie que la tâche existe toujours.
        self.assertTrue(Task.objects.filter(id=task.id).exists())

    # TEST 8 : empêcher un visiteur non connecté de consulter les tâches.
    def test_unauthenticated_user_cannot_list_tasks(self):

        # On retire l'authentification pour simuler un visiteur.
        self.client.force_authenticate(user=None)

        # Le visiteur tente de consulter la liste des tâches.
        response = self.client.get('/api/tasks/')

        # 401 signifie que l'authentification est nécessaire.
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # TEST 9 : empêcher un visiteur non connecté de créer une tâche.
    def test_unauthenticated_user_cannot_create_task(self):

        # On simule un visiteur qui n'est pas connecté.
        self.client.force_authenticate(user=None)

        # Données que le visiteur essaie d'envoyer.
        data = {
            'title': 'Tâche créée sans connexion',
            'description': 'Cette création doit être refusée',
            'completed': False
        }

        # Le visiteur tente de créer une tâche.
        response = self.client.post('/api/tasks/', data)

        # L'API doit répondre 401.
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # Aucune tâche ne doit avoir été créée.
        self.assertEqual(Task.objects.count(), 0)

    # TEST 10 : empêcher un visiteur non connecté de modifier une tâche.
    def test_unauthenticated_user_cannot_update_task(self):

        # On crée une tâche appartenant à notre utilisateur connecté.
        task = Task.objects.create(
            title='Tâche originale',
            description='Cette tâche ne doit pas être modifiée',
            owner=self.user
        )

        # On retire l'authentification.
        self.client.force_authenticate(user=None)

        # Le visiteur tente de modifier le titre.
        data = {
            'title': 'Titre modifié sans autorisation'
        }

        response = self.client.patch(
            f'/api/tasks/{task.id}/',
            data,
            format='json'
        )

        # La modification doit être refusée avec le code 401.
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # On recharge la tâche depuis la base.
        task.refresh_from_db()

        # On vérifie que le titre original n'a pas changé.
        self.assertEqual(task.title, 'Tâche originale')

    # TEST 11 : empêcher un visiteur non connecté de supprimer une tâche.
    def test_unauthenticated_user_cannot_delete_task(self):

        # On crée une tâche appartenant à notre utilisateur.
        task = Task.objects.create(
            title='Tâche à protéger',
            description='Un visiteur ne doit pas pouvoir la supprimer',
            owner=self.user
        )

        # On retire l'authentification pour simuler un visiteur.
        self.client.force_authenticate(user=None)

        # Le visiteur tente de supprimer la tâche.
        response = self.client.delete(
            f'/api/tasks/{task.id}/'
        )

        # On attend une réponse 401 : accès non autorisé.
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # On vérifie que la tâche existe toujours dans la base.
        self.assertTrue(Task.objects.filter(id=task.id).exists())
