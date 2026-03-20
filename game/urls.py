from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('module1/', views.module1, name='module1'),
    path('module2/', views.module2, name='module2'),
    path('module3/', views.module3, name='module3'),
    path('api/save-idea/', views.save_idea, name='save_idea'),
    path('api/save-tech/', views.save_tech, name='save_tech'),  
    path('api/run-business/', views.run_business, name='run_business'),
    path('api/final-result/', views.final_result, name='final_result'),
    path('api/clear-session/', views.clear_game_session_view, name='clear_session'),
    path('api/reset-game/', views.reset_game, name='reset_game'),
    path('api/get-initial-state/', views.get_initial_state, name='get_initial_state'),  
]