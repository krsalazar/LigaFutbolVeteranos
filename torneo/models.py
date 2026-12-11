from django.db import models

class Torneo(models.Model):
    nombre = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    puntos_victoria = models.PositiveIntegerField(default=3)
    puntos_empate = models.PositiveIntegerField(default=1)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class Equipo(models.Model):
    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE, related_name='equipos')
    nombre = models.CharField(max_length=100)
    escudo = models.ImageField(upload_to='escudos/', blank=True, null=True)

    def __str__(self):
        return self.nombre

class Jugador(models.Model):
    POSICIONES = [
        ('POR', 'Portero'),
        ('DEF', 'Defensa'),
        ('MED', 'Mediocampista'),
        ('DEL', 'Delantero'),
    ]
    equipo = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='jugadores')
    nombre = models.CharField(max_length=100)
    dorsal = models.PositiveIntegerField(blank=True, null=True)
    posicion = models.CharField(max_length=3, choices=POSICIONES, default='MED')

    class Meta:
        verbose_name_plural = "Jugadores"

    def __str__(self):
        return f"{self.nombre} ({self.equipo.nombre})"

class Partido(models.Model):
    torneo = models.ForeignKey(Torneo, on_delete=models.CASCADE, related_name='partidos')
    jornada = models.PositiveIntegerField()
    equipo_local = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='partidos_local')
    equipo_visitante = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='partidos_visitante')
    fecha = models.DateTimeField(blank=True, null=True)
    goles_local = models.PositiveIntegerField(default=0)
    goles_visitante = models.PositiveIntegerField(default=0)
    jugado = models.BooleanField(default=False)

    class Meta:
        ordering = ['jornada', 'fecha']

    def __str__(self):
        return f"J{self.jornada}: {self.equipo_local} vs {self.equipo_visitante}"

class EstadisticaJugador(models.Model):
    partido = models.ForeignKey(Partido, on_delete=models.CASCADE, related_name='estadisticas')
    jugador = models.ForeignKey(Jugador, on_delete=models.CASCADE, related_name='estadisticas')
    goles = models.PositiveIntegerField(default=0)
    asistencias = models.PositiveIntegerField(default=0)
    tarjetas_amarillas = models.PositiveIntegerField(default=0)
    tarjetas_rojas = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Estadísticas de Jugadores"
        unique_together = ('partido', 'jugador')

    def __str__(self):
        return f"{self.jugador.nombre} - {self.partido}"