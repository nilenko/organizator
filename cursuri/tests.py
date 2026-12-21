from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Curs, Notita, Tema


class ModeleTest(TestCase):
    def setUp(self):
        self.curs = Curs.objects.create(nume="Medii și instrumente de programare", profesor="Tușe Delia")

    def test_tema_depasita(self):
        tema = Tema.objects.create(curs=self.curs, titlu="Veche", deadline=timezone.now() - timedelta(days=1))
        self.assertTrue(tema.depasita)
        self.assertFalse(tema.aproape)

    def test_tema_aproape_de_deadline(self):
        tema = Tema.objects.create(curs=self.curs, titlu="Curând", deadline=timezone.now() + timedelta(days=2))
        self.assertTrue(tema.aproape)
        self.assertFalse(tema.depasita)

    def test_tema_realizata_nu_e_depasita(self):
        tema = Tema.objects.create(
            curs=self.curs, titlu="Gata",
            deadline=timezone.now() - timedelta(days=1),
            stare=Tema.Stare.REALIZATA,
        )
        self.assertFalse(tema.depasita)


class ViewsTest(TestCase):
    def setUp(self):
        self.curs = Curs.objects.create(nume="Medii", profesor="Tușe Delia")
        self.tema = Tema.objects.create(
            curs=self.curs, titlu="Tema 1", deadline=timezone.now() + timedelta(days=1)
        )

    def test_acasa_se_incarca(self):
        raspuns = self.client.get(reverse("acasa"))
        self.assertEqual(raspuns.status_code, 200)

    def test_bifeaza_comuta_starea(self):
        self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]))
        self.tema.refresh_from_db()
        self.assertEqual(self.tema.stare, Tema.Stare.REALIZATA)

        self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]))
        self.tema.refresh_from_db()
        self.assertEqual(self.tema.stare, Tema.Stare.DE_FACUT)

    def test_notita_atasata_temei(self):
        self.client.post(reverse("notita_tema", args=[self.tema.pk]), {"text": "Reține API-ul"})
        self.assertEqual(self.tema.notite.count(), 1)
        self.assertEqual(Notita.objects.get().curs, self.curs)

    def test_notita_goala_nu_se_salveaza(self):
        self.client.post(reverse("notita_tema", args=[self.tema.pk]), {"text": "   "})
        self.assertEqual(Notita.objects.count(), 0)

    def test_creare_tema_din_formular(self):
        self.client.post(reverse("tema_nou"), {
            "curs": self.curs.pk,
            "titlu": "Temă nouă",
            "descriere": "",
            "deadline": "2030-01-10T12:00",
            "stare": Tema.Stare.DE_FACUT,
        })
        self.assertTrue(Tema.objects.filter(titlu="Temă nouă").exists())

    def test_stergere_curs_sterge_temele(self):
        self.client.post(reverse("curs_sterge", args=[self.curs.pk]))
        self.assertFalse(Curs.objects.exists())
        self.assertFalse(Tema.objects.exists())
