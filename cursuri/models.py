from datetime import timedelta

from django.db import models
from django.utils import timezone


class Curs(models.Model):
    class Zi(models.TextChoices):
        LUNI = "luni", "Luni"
        MARTI = "marti", "Marți"
        MIERCURI = "miercuri", "Miercuri"
        JOI = "joi", "Joi"
        VINERI = "vineri", "Vineri"
        SAMBATA = "sambata", "Sâmbătă"
        DUMINICA = "duminica", "Duminică"

    nume = models.CharField(max_length=100)
    profesor = models.CharField(max_length=100, blank=True)
    zi = models.CharField(max_length=10, choices=Zi.choices, blank=True)
    ora = models.TimeField(null=True, blank=True)

    class Meta:
        ordering = ["nume"]
        verbose_name_plural = "cursuri"

    def __str__(self):
        return self.nume

    @property
    def orar(self):
        """Textul orarului, de exemplu „Marți, 10:00”, sau gol dacă nu e setat."""
        if not self.zi:
            return ""
        zi = self.get_zi_display()
        return f"{zi}, {self.ora:%H:%M}" if self.ora else zi


class Tema(models.Model):
    class Stare(models.TextChoices):
        DE_FACUT = "de_facut", "De făcut"
        IN_LUCRU = "in_lucru", "În lucru"
        REALIZATA = "realizata", "Realizată"

    curs = models.ForeignKey(Curs, on_delete=models.CASCADE, related_name="teme")
    titlu = models.CharField(max_length=200)
    descriere = models.TextField(blank=True)
    deadline = models.DateTimeField()
    stare = models.CharField(max_length=20, choices=Stare.choices, default=Stare.DE_FACUT)

    class Meta:
        ordering = ["deadline"]
        verbose_name_plural = "teme"

    def __str__(self):
        return f"{self.titlu} ({self.curs.nume})"

    @property
    def depasita(self):
        return self.stare != self.Stare.REALIZATA and self.deadline < timezone.now()

    @property
    def aproape(self):
        acum = timezone.now()
        return (
            self.stare != self.Stare.REALIZATA
            and acum <= self.deadline <= acum + timedelta(days=3)
        )


class Notita(models.Model):
    curs = models.ForeignKey(
        Curs, on_delete=models.CASCADE, related_name="notite", null=True, blank=True
    )
    tema = models.ForeignKey(
        Tema, on_delete=models.CASCADE, related_name="notite", null=True, blank=True
    )
    text = models.TextField()
    creata_la = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creata_la"]
        verbose_name_plural = "notițe"

    def __str__(self):
        return self.text[:50]
