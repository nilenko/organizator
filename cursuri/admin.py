
from django.contrib import admin

from .models import Curs, Notita, Tema


@admin.register(Curs)
class CursAdmin(admin.ModelAdmin):
    list_display = ("nume", "profesor")


@admin.register(Tema)
class TemaAdmin(admin.ModelAdmin):
    list_display = ("titlu", "curs", "deadline", "stare")
    list_filter = ("stare", "curs")


@admin.register(Notita)
class NotitaAdmin(admin.ModelAdmin):
    list_display = ("text", "curs", "tema", "creata_la")
