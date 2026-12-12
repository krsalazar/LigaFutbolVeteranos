from collections import defaultdict
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils import timezone
from .models import Torneo, Equipo, Partido
from .services import obtener_tabla_posiciones, obtener_tabla_goleadores
from .forms import PartidoManualForm, ResultadoForm, JugadorForm, EstadisticaFormSet


def inicio(request):
    torneos = Torneo.objects.all().order_by('-activo', '-fecha_inicio')
    torneo_id = request.GET.get('torneo')

    if torneo_id:
        torneo = get_object_or_404(Torneo, id=torneo_id)
    else:
        torneo = torneos.filter(activo=True).first() or torneos.first()

    tabla = []
    goleadores = []
    jornadas = defaultdict(list)

    if torneo:
        tabla = obtener_tabla_posiciones(torneo)
        goleadores = obtener_tabla_goleadores(torneo)
        partidos = torneo.partidos.select_related('equipo_local', 'equipo_visitante').all()
        for partido in partidos:
            jornadas[partido.jornada].append(partido)

    context = {
        'torneos': torneos,
        'torneo': torneo,
        'tabla': tabla,
        'goleadores': goleadores,
        'jornadas': dict(sorted(jornadas.items())),
    }
    return render(request, 'torneo/inicio.html', context)


def crear_partido(request, torneo_id):
    torneo = get_object_or_404(Torneo, id=torneo_id)

    if request.method == 'POST':
        form = PartidoManualForm(request.POST, torneo=torneo)
        if form.is_valid():
            partido = form.save(commit=False)
            partido.torneo = torneo
            partido.save()
            messages.success(request, f"Partido J{partido.jornada} registrado correctamente.")
            return redirect(f"/?torneo={torneo.id}")
    else:
        form = PartidoManualForm(torneo=torneo)

    return render(request, 'torneo/partido_form.html', {
        'form': form,
        'torneo': torneo,
        'titulo': f"Agregar Partido Manual — {torneo.nombre}",
    })


def registrar_resultado(request, partido_id):
    partido = get_object_or_404(Partido, id=partido_id)

    if request.method == 'POST':
        form = ResultadoForm(request.POST, instance=partido)
        formset = EstadisticaFormSet(
            request.POST,
            instance=partido,
            form_kwargs={'partido': partido}
        )
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(
                request,
                f"Resultado y estadísticas guardados: {partido.equipo_local} {partido.goles_local} - {partido.goles_visitante} {partido.equipo_visitante}"
            )
            return redirect(f"/?torneo={partido.torneo.id}")
    else:
        form = ResultadoForm(instance=partido)
        formset = EstadisticaFormSet(
            instance=partido,
            form_kwargs={'partido': partido}
        )

    return render(request, 'torneo/resultado_form.html', {
        'form': form,
        'formset': formset,
        'partido': partido,
        'torneo': partido.torneo,
    })


def detalle_equipo(request, equipo_id):
    equipo = get_object_or_404(Equipo, id=equipo_id)

    if request.method == 'POST':
        jugador_form = JugadorForm(request.POST)
        if jugador_form.is_valid():
            jugador = jugador_form.save(commit=False)
            jugador.equipo = equipo
            jugador.save()
            messages.success(request, f"Jugador {jugador.nombre} agregado a {equipo.nombre}.")
            return redirect('detalle_equipo', equipo_id=equipo.id)
    else:
        jugador_form = JugadorForm()

    filtro_jugado = Q(estadisticas__partido__jugado=True)
    jugadores = equipo.jugadores.annotate(
        total_goles=Sum('estadisticas__goles', filter=filtro_jugado, default=0),
        total_asistencias=Sum('estadisticas__asistencias', filter=filtro_jugado, default=0),
        total_amarillas=Sum('estadisticas__tarjetas_amarillas', filter=filtro_jugado, default=0),
        total_rojas=Sum('estadisticas__tarjetas_rojas', filter=filtro_jugado, default=0),
    ).order_by('dorsal', 'nombre')

    partidos = Partido.objects.filter(
        Q(equipo_local=equipo) | Q(equipo_visitante=equipo)
    ).select_related('equipo_local', 'equipo_visitante').order_by('jornada', 'fecha')

    return render(request, 'torneo/detalle_equipo.html', {
        'equipo': equipo,
        'jugadores': jugadores,
        'partidos': partidos,
        'jugador_form': jugador_form,
    })

def reporte_imprimir(request, torneo_id, seccion='completo'):
    torneo = get_object_or_404(Torneo, id=torneo_id)

    secciones_validas = ['posiciones', 'calendario', 'goleadores', 'completo']
    if seccion not in secciones_validas:
        seccion = 'completo'

    tabla = []
    goleadores = []
    jornadas = defaultdict(list)

    if seccion in ['posiciones', 'completo']:
        tabla = obtener_tabla_posiciones(torneo)

    if seccion in ['calendario', 'completo']:
        partidos = torneo.partidos.select_related('equipo_local', 'equipo_visitante').all()
        for partido in partidos:
            jornadas[partido.jornada].append(partido)

    if seccion in ['goleadores', 'completo']:
        goleadores = obtener_tabla_goleadores(torneo, limite=30)

    titulos = {
        'posiciones': 'Tabla de Posiciones',
        'calendario': 'Calendario de Juegos y Resultados',
        'goleadores': 'Tabla de Goleadores',
        'completo': 'Reporte Completo del Torneo',
    }

    return render(request, 'torneo/reporte_pdf.html', {
        'torneo': torneo,
        'seccion': seccion,
        'titulo_reporte': titulos[seccion],
        'tabla': tabla,
        'jornadas': dict(sorted(jornadas.items())),
        'goleadores': goleadores,
        'fecha_generacion': timezone.localtime(timezone.now()),
    })