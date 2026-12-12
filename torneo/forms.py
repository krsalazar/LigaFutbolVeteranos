from django import forms
from django.forms import inlineformset_factory
from .models import Partido, Equipo, Jugador, EstadisticaJugador


class PartidoManualForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = [
            'jornada', 'equipo_local', 'equipo_visitante',
            'fecha', 'goles_local', 'goles_visitante', 'jugado'
        ]
        widgets = {
            'jornada': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'equipo_local': forms.Select(attrs={'class': 'form-select'}),
            'equipo_visitante': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'goles_local': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'goles_visitante': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'jugado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, torneo=None, **kwargs):
        super().__init__(*args, **kwargs)
        if torneo:
            equipos = Equipo.objects.filter(torneo=torneo).order_by('nombre')
            self.fields['equipo_local'].queryset = equipos
            self.fields['equipo_visitante'].queryset = equipos

    def clean(self):
        cleaned_data = super().clean()
        local = cleaned_data.get('equipo_local')
        visitante = cleaned_data.get('equipo_visitante')
        if local and visitante and local == visitante:
            raise forms.ValidationError("El equipo local y el visitante no pueden ser el mismo.")
        return cleaned_data


class ResultadoForm(forms.ModelForm):
    class Meta:
        model = Partido
        fields = ['goles_local', 'goles_visitante', 'jugado']
        widgets = {
            'goles_local': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'goles_visitante': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'jugado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class JugadorForm(forms.ModelForm):
    class Meta:
        model = Jugador
        fields = ['nombre', 'dorsal', 'posicion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'dorsal': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 99}),
            'posicion': forms.Select(attrs={'class': 'form-select'}),
        }


class EstadisticaJugadorForm(forms.ModelForm):
    class Meta:
        model = EstadisticaJugador
        fields = ['jugador', 'goles', 'asistencias', 'tarjetas_amarillas', 'tarjetas_rojas']
        widgets = {
            'jugador': forms.Select(attrs={'class': 'form-select form-select-sm'}),
            'goles': forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 0}),
            'asistencias': forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 0}),
            'tarjetas_amarillas': forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 0}),
            'tarjetas_rojas': forms.NumberInput(attrs={'class': 'form-control form-control-sm', 'min': 0}),
        }

    def __init__(self, *args, partido=None, **kwargs):
        super().__init__(*args, **kwargs)
        if partido:
            # Filtra el selector para mostrar solo jugadores de los dos equipos del partido
            self.fields['jugador'].queryset = Jugador.objects.filter(
                equipo__in=[partido.equipo_local, partido.equipo_visitante]
            ).select_related('equipo').order_by('equipo__nombre', 'nombre')


EstadisticaFormSet = inlineformset_factory(
    Partido,
    EstadisticaJugador,
    form=EstadisticaJugadorForm,
    extra=4,
    can_delete=True,
)