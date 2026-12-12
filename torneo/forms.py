from django import forms
from .models import Partido, Equipo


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