from django.db.models import Sum
from .models import Partido, EstadisticaJugador


def generar_calendario(torneo, ida_y_vuelta=False):
    """
    Genera un calendario automático todos contra todos (Round-Robin).
    Protege torneos en curso: si ya existen partidos, no los sobrescribe.
    """
    if torneo.partidos.exists():
        return 0, "Este torneo ya tiene partidos registrados. Elimínalos primero si deseas regenerar el calendario."

    equipos = list(torneo.equipos.all())
    if len(equipos) < 2:
        return 0, "Se necesitan al menos 2 equipos para generar un calendario."

    # Si el número de equipos es impar, agregamos None para representar la jornada de descanso
    if len(equipos) % 2 != 0:
        equipos.append(None)

    num_equipos = len(equipos)
    num_jornadas = num_equipos - 1
    mitad = num_equipos // 2
    partidos_a_crear = []
    rotacion = equipos[:]

    for jornada in range(1, num_jornadas + 1):
        for i in range(mitad):
            local = rotacion[i]
            visitante = rotacion[num_equipos - 1 - i]

            if local is not None and visitante is not None:
                # Alterna localía en jornadas pares para mayor equilibrio
                if jornada % 2 == 0:
                    local, visitante = visitante, local

                partidos_a_crear.append(
                    Partido(
                        torneo=torneo,
                        jornada=jornada,
                        equipo_local=local,
                        equipo_visitante=visitante,
                    )
                )

        # Método del círculo: fija el primer equipo y rota el resto
        rotacion = [rotacion[0]] + [rotacion[-1]] + rotacion[1:-1]

    if ida_y_vuelta:
        partidos_vuelta = [
            Partido(
                torneo=torneo,
                jornada=p.jornada + num_jornadas,
                equipo_local=p.equipo_visitante,
                equipo_visitante=p.equipo_local,
            )
            for p in partidos_a_crear
        ]
        partidos_a_crear.extend(partidos_vuelta)

    Partido.objects.bulk_create(partidos_a_crear)
    return len(partidos_a_crear), f"Se generaron {len(partidos_a_crear)} partidos correctamente."


def obtener_tabla_posiciones(torneo):
    """
    Calcula dinámicamente la tabla de posiciones usando los partidos marcados como jugados.
    """
    tabla = {}
    for equipo in torneo.equipos.all():
        tabla[equipo.id] = {
            'equipo': equipo,
            'pj': 0,
            'pg': 0,
            'pe': 0,
            'pp': 0,
            'gf': 0,
            'gc': 0,
            'dg': 0,
            'pts': 0,
        }

    partidos_jugados = torneo.partidos.filter(jugado=True)

    for p in partidos_jugados:
        local = tabla.get(p.equipo_local_id)
        visitante = tabla.get(p.equipo_visitante_id)

        if not local or not visitante:
            continue

        local['pj'] += 1
        visitante['pj'] += 1

        local['gf'] += p.goles_local
        local['gc'] += p.goles_visitante
        visitante['gf'] += p.goles_visitante
        visitante['gc'] += p.goles_local

        if p.goles_local > p.goles_visitante:
            local['pg'] += 1
            local['pts'] += torneo.puntos_victoria
            visitante['pp'] += 1
        elif p.goles_local < p.goles_visitante:
            visitante['pg'] += 1
            visitante['pts'] += torneo.puntos_victoria
            local['pp'] += 1
        else:
            local['pe'] += 1
            visitante['pe'] += 1
            local['pts'] += torneo.puntos_empate
            visitante['pts'] += torneo.puntos_empate

    for fila in tabla.values():
        fila['dg'] = fila['gf'] - fila['gc']

    # Criterios de desempate: Puntos, Diferencia de goles, Goles a favor, Nombre
    return sorted(
        tabla.values(),
        key=lambda x: (-x['pts'], -x['dg'], -x['gf'], x['equipo'].nombre)
    )


def obtener_tabla_goleadores(torneo, limite=15):
    """
    Devuelve los máximos goleadores del torneo ordenados de mayor a menor.
    """
    return (
        EstadisticaJugador.objects
        .filter(partido__torneo=torneo, partido__jugado=True)
        .values('jugador__id', 'jugador__nombre', 'jugador__equipo__nombre')
        .annotate(
            total_goles=Sum('goles'),
            total_asistencias=Sum('asistencias'),
            total_amarillas=Sum('tarjetas_amarillas'),
            total_rojas=Sum('tarjetas_rojas'),
        )
        .filter(total_goles__gt=0)
        .order_by('-total_goles', '-total_asistencias', 'jugador__nombre')[:limite]
    )