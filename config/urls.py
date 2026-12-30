
from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

# Imports pour la documentation Swagger
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # Administration Django
    path('admin/', admin.site.urls),

    # Routes de notre API
    path('api/', include('tasks.urls')),

    # Route pour obtenir un token
    path('api-token-auth/', obtain_auth_token),

    # Génération du schéma OpenAPI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    # Documentation interactive Swagger
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui',
    ),

    # Documentation ReDoc
    path(
        'api/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc',
    ),
]
