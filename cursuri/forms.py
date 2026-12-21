from django import forms

from .models import Curs, Notita, Tema


class CursForm(forms.ModelForm):
    class Meta:
        model = Curs
        fields = ["nume", "profesor", "zi", "ora"]
        labels = {
            "nume": "Numele cursului",
            "profesor": "Profesor",
            "zi": "Ziua cursului",
            "ora": "Ora",
        }
        widgets = {
            "ora": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }


class TemaForm(forms.ModelForm):
    deadline = forms.DateTimeField(
        label="Deadline",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )

    class Meta:
        model = Tema
        fields = ["curs", "titlu", "descriere", "deadline", "stare"]
        labels = {"curs": "Curs", "titlu": "Titlu", "descriere": "Descriere", "stare": "Stare"}


class NotitaForm(forms.ModelForm):
    class Meta:
        model = Notita
        fields = ["text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 3, "placeholder": "Scrie o notiță..."})}
        labels = {"text": ""}
