# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('rfps/', views.create_rfp, name='create_rfp'),
    path('rfps/list/', views.list_rfps, name='list_rfps'),
    path('rfps/<int:rfp_id>/', views.get_rfp, name='get_rfp'),
]