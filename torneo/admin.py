from django.contrib import admin
from .models import Torneo, Equipo, Jugador, Partido, EstadisticaJugador

class JugadorInline(admin.TabularInline):
    model = Jugador
    extra = 3

@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'torneo')
    list_filter = ('torneo',)
    inlines = [JugadorInline]

class EstadisticaInline(admin.TabularInline):
    model = EstadisticaJugador
    extra = 2

@admin.register(Partido)
class PartidoAdmin(admin.ModelAdmin):
    list_display = ('jornada', 'equipo_local', 'goles_local', 'goles_visitante', 'equipo_visitante', 'jugado')
    list_filter = ('torneo', 'jornada', 'jugado')
    inlines = [EstadisticaInline]

admin.site.register(Torneo)
admin.site.register(Jugador)
admin.site.register(EstadisticaJugador)