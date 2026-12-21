from datetime import timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CursForm, MaterialForm, NotitaForm, TemaForm
from .models import Curs, Material, Notita, Tema


def _inapoi(request, implicit):
    """Revine la pagina de unde s-a trimis formularul, dacă e sigură."""
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(implicit)


CERC = 2 * 3.14159265 * 52  # lungimea cercului progresului (r = 52)


def _salut(acum):
    ora = timezone.localtime(acum).hour
    if ora < 12:
        return "Bună dimineața"
    if ora < 18:
        return "Bună ziua"
    return "Bună seara"


def acasa(request):
    acum = timezone.now()
    azi = timezone.localdate(acum)
    limita = acum + timedelta(days=3)
    toate = Tema.objects.all()
    deschise = Tema.objects.select_related("curs").exclude(stare=Tema.Stare.REALIZATA)
    nr_teme = toate.count()
    nr_realizate = toate.filter(stare=Tema.Stare.REALIZATA).count()
    procent = round(100 * nr_realizate / nr_teme) if nr_teme else 0
    return render(request, "cursuri/acasa.html", {
        "salut": _salut(acum),
        "urgente": deschise.filter(deadline__lte=limita).order_by("deadline"),
        "viitoare": deschise.filter(deadline__gt=limita).order_by("deadline"),
        "teme_azi": deschise.filter(deadline__date=azi).order_by("deadline"),
        "nr_cursuri": Curs.objects.count(),
        "nr_teme": nr_teme,
        "nr_realizate": nr_realizate,
        "procent": procent,
        "azi": azi,
        "cerc_offset": round(CERC * (1 - procent / 100), 1),
    })


# --- Cursuri -----------------------------------------------------------

def curs_lista(request):
    return render(request, "cursuri/curs_lista.html", {"cursuri": Curs.objects.all()})


def curs_detaliu(request, pk):
    curs = get_object_or_404(Curs, pk=pk)
    return render(request, "cursuri/curs_detaliu.html", {
        "curs": curs,
        "teme": curs.teme.select_related("curs"),
        "notite": curs.notite.filter(tema__isnull=True),
        "form_notita": NotitaForm(),
        "materiale": curs.materiale.all(),
        "form_material": MaterialForm(),
    })


def curs_nou(request):
    form = CursForm(request.POST or None)
    if form.is_valid():
        curs = form.save()
        messages.success(request, "Cursul a fost adăugat.")
        return redirect("curs_detaliu", pk=curs.pk)
    return render(request, "cursuri/formular.html", {"form": form, "titlu": "Curs nou"})


def curs_editeaza(request, pk):
    curs = get_object_or_404(Curs, pk=pk)
    form = CursForm(request.POST or None, instance=curs)
    if form.is_valid():
        form.save()
        messages.success(request, "Cursul a fost modificat.")
        return redirect("curs_detaliu", pk=curs.pk)
    return render(request, "cursuri/formular.html", {"form": form, "titlu": "Editează cursul"})


@require_POST
def curs_sterge(request, pk):
    curs = get_object_or_404(Curs, pk=pk)
    curs.delete()
    messages.success(request, "Cursul și temele lui au fost șterse.")
    return redirect("curs_lista")


# --- Teme --------------------------------------------------------------

def teme_lista(request):
    teme = Tema.objects.select_related("curs")
    curs_id = request.GET.get("curs", "")
    stare = request.GET.get("stare", "")
    vedere = request.GET.get("vedere", "toate")
    acum = timezone.now()
    azi = timezone.localdate(acum)
    if curs_id:
        teme = teme.filter(curs_id=curs_id)
    if stare:
        teme = teme.filter(stare=stare)
    if vedere == "azi":
        teme = teme.filter(deadline__date=azi).exclude(stare=Tema.Stare.REALIZATA)
    elif vedere == "saptamana":
        sfarsit = azi + timedelta(days=7)
        teme = teme.filter(deadline__date__gte=azi, deadline__date__lte=sfarsit).exclude(
            stare=Tema.Stare.REALIZATA)
    elif vedere == "depasite":
        teme = teme.filter(deadline__lt=acum).exclude(stare=Tema.Stare.REALIZATA)
    else:
        vedere = "toate"
    return render(request, "cursuri/teme_lista.html", {
        "teme": teme,
        "cursuri": Curs.objects.all(),
        "stari": Tema.Stare.choices,
        "curs_sel": curs_id,
        "stare_sel": stare,
        "vedere_sel": vedere,
    })


def tema_nou(request, curs_pk=None):
    initial = {"curs": curs_pk} if curs_pk else {}
    form = TemaForm(request.POST or None, initial=initial)
    if form.is_valid():
        tema = form.save()
        messages.success(request, "Tema a fost adăugată.")
        return redirect("tema_detaliu", pk=tema.pk)
    return render(request, "cursuri/formular.html", {"form": form, "titlu": "Temă nouă"})


def tema_detaliu(request, pk):
    tema = get_object_or_404(Tema.objects.select_related("curs"), pk=pk)
    return render(request, "cursuri/tema_detaliu.html", {
        "tema": tema,
        "notite": tema.notite.all(),
        "form_notita": NotitaForm(),
    })


def tema_editeaza(request, pk):
    tema = get_object_or_404(Tema, pk=pk)
    form = TemaForm(request.POST or None, instance=tema)
    if form.is_valid():
        form.save()
        messages.success(request, "Tema a fost modificată.")
        return redirect("tema_detaliu", pk=tema.pk)
    return render(request, "cursuri/formular.html", {"form": form, "titlu": "Editează tema"})


@require_POST
def tema_sterge(request, pk):
    tema = get_object_or_404(Tema, pk=pk)
    curs_pk = tema.curs_id
    tema.delete()
    messages.success(request, "Tema a fost ștearsă.")
    return redirect("curs_detaliu", pk=curs_pk)


@require_POST
def tema_bifeaza(request, pk):
    tema = get_object_or_404(Tema, pk=pk)
    if tema.stare == Tema.Stare.REALIZATA:
        tema.stare = Tema.Stare.DE_FACUT
    else:
        tema.stare = Tema.Stare.REALIZATA
    tema.save(update_fields=["stare"])
    messages.success(request, f"Tema „{tema.titlu}” este acum: {tema.get_stare_display()}.")
    return _inapoi(request, "acasa")


# --- Notițe ------------------------------------------------------------

@require_POST
def notita_nou(request, curs_pk=None, tema_pk=None):
    form = NotitaForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Notița nu poate fi goală.")
        return _inapoi(request, "acasa")

    notita = form.save(commit=False)
    if tema_pk:
        tema = get_object_or_404(Tema, pk=tema_pk)
        notita.tema = tema
        notita.curs = tema.curs
        destinatie = redirect("tema_detaliu", pk=tema.pk)
    else:
        notita.curs = get_object_or_404(Curs, pk=curs_pk)
        destinatie = redirect("curs_detaliu", pk=notita.curs.pk)
    notita.save()
    messages.success(request, "Notița a fost salvată.")
    return destinatie


@require_POST
def notita_sterge(request, pk):
    get_object_or_404(Notita, pk=pk).delete()
    messages.success(request, "Notița a fost ștearsă.")
    return _inapoi(request, "acasa")


# --- Materiale de curs -------------------------------------------------

@require_POST
def material_nou(request, curs_pk):
    curs = get_object_or_404(Curs, pk=curs_pk)
    form = MaterialForm(request.POST, request.FILES)
    if form.is_valid():
        material = form.save(commit=False)
        material.curs = curs
        material.save()
        messages.success(request, f"Materialul „{material.nume_afisare}” a fost încărcat.")
    else:
        for eroare in form.errors.get("fisier", ["Fișierul nu a putut fi încărcat."]):
            messages.error(request, eroare)
    return redirect("curs_detaliu", pk=curs.pk)


@require_POST
def material_sterge(request, pk):
    material = get_object_or_404(Material, pk=pk)
    curs_pk = material.curs_id
    nume = material.nume_afisare
    material.fisier.delete(save=False)
    material.delete()
    messages.success(request, f"Materialul „{nume}” a fost șters.")
    return redirect("curs_detaliu", pk=curs_pk)
