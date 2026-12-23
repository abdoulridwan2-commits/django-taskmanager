from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('admin/', admin.site.urls),

    # Routes de notre API
    path('api/', include('tasks.urls')),

    # Route pour obtenir un token
    path('api-token-auth/', obtain_auth_token),
]