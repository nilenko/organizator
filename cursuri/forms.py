import os

from django import forms

from .models import Curs, Material, Notita, Tema

EXTENSII_MATERIAL = [".pdf", ".ppt", ".pptx", ".doc", ".docx"]
DIMENSIUNE_MAX_MB = 20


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


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ["fisier"]
        labels = {"fisier": "Fișier (PDF, PowerPoint sau Word, max. 20 MB)"}
        widgets = {"fisier": forms.ClearableFileInput(attrs={"accept": ",".join(EXTENSII_MATERIAL)})}

    def clean_fisier(self):
        fisier = self.cleaned_data["fisier"]
        extensie = os.path.splitext(fisier.name)[1].lower()
        if extensie not in EXTENSII_MATERIAL:
            raise forms.ValidationError(
                "Tip de fișier nepermis. Încarcă un PDF, PowerPoint (.ppt, .pptx) sau Word (.doc, .docx)."
            )
        if fisier.size > DIMENSIUNE_MAX_MB * 1024 * 1024:
            raise forms.ValidationError(f"Fișierul depășește {DIMENSIUNE_MAX_MB} MB.")
        return fisier
