from collections import defaultdict
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Torneo, Partido
from .services import obtener_tabla_posiciones, obtener_tabla_goleadores
from .forms import PartidoManualForm, ResultadoForm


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
        if form.is_valid():
            form.save()
            messages.success(request, f"Resultado actualizado: {partido.equipo_local} {partido.goles_local} - {partido.goles_visitante} {partido.equipo_visitante}")
            return redirect(f"/?torneo={partido.torneo.id}")
    else:
        form = ResultadoForm(instance=partido)

    return render(request, 'torneo/partido_form.html', {
        'form': form,
        'torneo': partido.torneo,
        'partido': partido,
        'titulo': f"Resultado J{partido.jornada}: {partido.equipo_local} vs {partido.equipo_visitante}",
    })