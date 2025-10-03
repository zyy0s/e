from django.urls import path
from . import views

app_name = 'print_manager'

urlpatterns = [
    path('', views.index, name='index'),
    path('submit/', views.submit_request, name='submit'),
    path('thankyou/', views.thankyou, name='thankyou'),

    # coordinator
    path('coordinator/login/', views.coordinator_login, name='coordinator_login'),
    path('coordinator/dashboard/', views.coordinator_dashboard, name='coordinator_dashboard'),
    path('coordinator/detail/<int:pk>/', views.coordinator_detail, name='coordinator_detail'),
    path('coordinator/action/<int:pk>/', views.coordinator_action, name='coordinator_action'),
]
