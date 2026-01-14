# vendor/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_vendors, name='list_vendors'),
    path('create/', views.create_vendor, name='create_vendor'),
]