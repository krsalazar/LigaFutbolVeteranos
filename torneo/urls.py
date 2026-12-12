from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('torneo/<int:torneo_id>/partido/nuevo/', views.crear_partido, name='crear_partido'),
    path('partido/<int:partido_id>/resultado/', views.registrar_resultado, name='registrar_resultado'),
    path('equipo/<int:equipo_id>/', views.detalle_equipo, name='detalle_equipo'),
    path('torneo/<int:torneo_id>/reporte/<str:seccion>/', views.reporte_imprimir, name='reporte_imprimir'),
]