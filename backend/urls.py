"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/stable/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from 'other_app.views' import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from graphene_django.views import GraphQLView

urlpatterns = [
    # Panel de administración predeterminado de Django
    path('admin/', admin.site.urls),
    
    # Endpoint único de GraphQL para la comunicación con el frontend
    # csrf_exempt se utiliza para permitir peticiones POST externas sin tokens CSRF tradicionales
    path('graphql/', csrf_exempt(GraphQLView.as_view(graphiql=True))),
]