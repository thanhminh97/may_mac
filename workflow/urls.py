from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('orders/', views.workorder_list, name='workorder_list'),
    path('orders/create/', views.workorder_create, name='workorder_create'),
    path('orders/<int:pk>/', views.workorder_detail, name='workorder_detail'),
    path('orders/<int:pk>/edit/', views.workorder_update, name='workorder_update'),
    path('orders/<int:pk>/delete/', views.workorder_delete, name='workorder_delete'),
]
