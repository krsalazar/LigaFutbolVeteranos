from django.contrib import admin, messages
from .models import Torneo, Equipo, Jugador, Partido, EstadisticaJugador
from .services import generar_calendario


class JugadorInline(admin.TabularInline):
    model = Jugador
    extra = 3


class EstadisticaInline(admin.TabularInline):
    model = EstadisticaJugador
    extra = 2


@admin.register(Torneo)
class TorneoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'fecha_inicio', 'puntos_victoria', 'puntos_empate', 'activo')
    actions = ['generar_calendario_ida', 'generar_calendario_ida_vuelta']

    @admin.action(description="Generar calendario automático (Solo ida)")
    def generar_calendario_ida(self, request, queryset):
        for torneo in queryset:
            creados, mensaje = generar_calendario(torneo, ida_y_vuelta=False)
            nivel = messages.SUCCESS if creados > 0 else messages.WARNING
            self.message_user(request, f"{torneo.nombre}: {mensaje}", level=nivel)

    @admin.action(description="Generar calendario automático (Ida y vuelta)")
    def generar_calendario_ida_vuelta(self, request, queryset):
        for torneo in queryset:
            creados, mensaje = generar_calendario(torneo, ida_y_vuelta=True)
            nivel = messages.SUCCESS if creados > 0 else messages.WARNING
            self.message_user(request, f"{torneo.nombre}: {mensaje}", level=nivel)


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'torneo')
    list_filter = ('torneo',)
    inlines = [JugadorInline]


@admin.register(Partido)
class PartidoAdmin(admin.ModelAdmin):
    list_display = ('jornada', 'equipo_local', 'goles_local', 'goles_visitante', 'equipo_visitante', 'jugado', 'fecha')
    list_filter = ('torneo', 'jornada', 'jugado')
    list_editable = ('goles_local', 'goles_visitante', 'jugado')
    inlines = [EstadisticaInline]


admin.site.register(Jugador)
admin.site.register(EstadisticaJugador)