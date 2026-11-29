
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from usuarios import views
from prescripciones.views import nueva_receta
from farmacia.views import dispensar_receta
urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.inicio, name='inicio'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='usuarios/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'medico/',
        views.panel_medico,
        name='panel_medico'
    ),
    path(
    'medico/receta/<int:paciente_id>/',
    nueva_receta,
    name='nueva_receta'
    ),

    path(
        'farmacia/',
        views.panel_farmacia,
        name='panel_farmacia'
    ),
    path('farmacia/receta/<int:receta_id>/', dispensar_receta, name='dispensar_receta'),
]