from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.conf import settings
from django.conf.urls.static import static

from core import views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", views.home, name="home"),

    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("registro/", views.registro_view, name="registro"),
    path("perfil/", views.perfil_view, name="perfil"),
    path("perfil/editar/", views.editar_perfil_view, name="editar_perfil"),
    path(
        "alterar-senha/",
        auth_views.PasswordChangeView.as_view(
            template_name="usuario/alterar_senha.html",
            success_url=reverse_lazy("perfil"),
        ),
        name="alterar_senha",
    ),

    path("dashboard/", views.dashboard, name="dashboard"),
    path("relatorios/", views.relatorios, name="relatorios"),

    path("animais/", views.animal_list, name="animal_list"),
    path("animais/novo/", views.animal_create, name="animal_create"),
    path("animais/<int:pk>/", views.animal_detail, name="animal_detail"),
    path("vacinas/novo/<int:animal_id>/", views.vacina_create, name="vacina_create"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
