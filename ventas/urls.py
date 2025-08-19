from django.urls import path
from .views import create_acta

urlpatterns = [
    path('acta/create', create_acta, name = 'acta_create')
]