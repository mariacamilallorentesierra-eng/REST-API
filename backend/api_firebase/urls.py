from django.urls import path
from .views import TareaAPIView
from .views_auth import RegistroAPIView, LoginAPIView
from .views_perfil import PerfilImagenApiView

urlpatterns = [

    path('auth/registro/', RegistroAPIView.as_view(), name='api_registro'),
    path('auth/login/', LoginAPIView.as_view(), name='api_login'),

    path('tareas/', TareaAPIView.as_view(), name='api_firebase'),
    path('tareas/<str:tarea_id>/', TareaAPIView.as_view(), name='api_tarea_detalle'),
    path('tareas/<str:tarea_id>/delete/', TareaAPIView.as_view(), name='api_delete_tarea'),

    path('perfil/imagen/', PerfilImagenApiView.as_view(), name='api_perfil_imagen'),
    #as_view como vista reconoce q esa clase es una vista 
]