from datetime import timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CursForm, NotitaForm, TemaForm
from .models import Curs, Notita, Tema


def _inapoi(request, implicit):
    """Revine la pagina de unde s-a trimis formularul, dacă e sigură."""
    nxt = request.POST.get("next")
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(implicit)


def acasa(request):
    acum = timezone.now()
    limita = acum + timedelta(days=3)
    deschise = Tema.objects.select_related("curs").exclude(stare=Tema.Stare.REALIZATA)
    return render(request, "cursuri/acasa.html", {
        "urgente": deschise.filter(deadline__lte=limita).order_by("deadline"),
        "viitoare": deschise.filter(deadline__gt=limita).order_by("deadline"),
        "nr_cursuri": Curs.objects.count(),
        "nr_realizate": Tema.objects.filter(stare=Tema.Stare.REALIZATA).count(),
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
    if curs_id:
        teme = teme.filter(curs_id=curs_id)
    if stare:
        teme = teme.filter(stare=stare)
    return render(request, "cursuri/teme_lista.html", {
        "teme": teme,
        "cursuri": Curs.objects.all(),
        "stari": Tema.Stare.choices,
        "curs_sel": curs_id,
        "stare_sel": stare,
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
