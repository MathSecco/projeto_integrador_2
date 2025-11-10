from django.contrib import admin
from django.urls import path
from core import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("animais/", views.animal_list, name="animal_list"),
    path("animais/novo/", views.animal_create, name="animal_create"),
    path("animais/<int:pk>/", views.animal_detail, name="animal_detail"),
    path("vacinas/novo/<int:animal_id>/", views.vacina_create, name="vacina_create"),
    path("relatorios/", views.relatorios, name="relatorios"),
]