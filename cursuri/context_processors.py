from django.utils import timezone

from .models import Tema


def deadline_zile(request):
    """Lista zilelor (YYYY-MM-DD) care au cel puțin un deadline, pentru calendarul din bara de sus."""
    zile = set()
    for d in Tema.objects.exclude(deadline=None).values_list('deadline', flat=True):
        zile.add(timezone.localtime(d).date().isoformat())
    return {'zile_cu_deadline': sorted(zile)}
