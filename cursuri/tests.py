"""Teste pentru Organizator.

- ModeleTest, FiltrareTest: teste unitare (logica deadline-urilor, orarul, filtrele).
- ViewsTest, IntegrareTest: teste de integrare (cereri HTTP, formulare, baza de date).
Rulare: python manage.py test cursuri -v 2
"""
from datetime import time, timedelta

import os
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .context_processors import deadline_zile
from .models import Curs, Material, Notita, Tema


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

    def test_tema_departe_nu_e_nici_aproape_nici_depasita(self):
        tema = Tema.objects.create(curs=self.curs, titlu="Departe", deadline=timezone.now() + timedelta(days=30))
        self.assertFalse(tema.aproape)
        self.assertFalse(tema.depasita)

    def test_tema_realizata_nu_e_depasita(self):
        tema = Tema.objects.create(
            curs=self.curs, titlu="Gata",
            deadline=timezone.now() - timedelta(days=1),
            stare=Tema.Stare.REALIZATA,
        )
        self.assertFalse(tema.depasita)

    def test_orar_fara_zi_e_gol(self):
        self.assertEqual(self.curs.orar, "")

    def test_orar_cu_zi_si_ora(self):
        self.curs.zi = Curs.Zi.MARTI
        self.curs.ora = time(10, 0)
        self.assertEqual(self.curs.orar, "Marți, 10:00")

    def test_orar_doar_cu_zi(self):
        self.curs.zi = Curs.Zi.JOI
        self.assertEqual(self.curs.orar, "Joi")


class FiltrareTest(TestCase):
    """Vederile „azi”, „următoarele 7 zile” și „depășite” din lista de teme."""

    def setUp(self):
        self.curs = Curs.objects.create(nume="Grafică")
        acum = timezone.now()
        self.azi = Tema.objects.create(curs=self.curs, titlu="Azi", deadline=acum + timedelta(hours=2))
        self.peste_5 = Tema.objects.create(curs=self.curs, titlu="Peste 5 zile", deadline=acum + timedelta(days=5))
        self.peste_20 = Tema.objects.create(curs=self.curs, titlu="Peste 20 de zile", deadline=acum + timedelta(days=20))
        self.veche = Tema.objects.create(curs=self.curs, titlu="Veche", deadline=acum - timedelta(days=2))

    def _titluri(self, vedere):
        raspuns = self.client.get(reverse("teme_lista"), {"vedere": vedere})
        return {t.titlu for t in raspuns.context["teme"]}

    def test_vedere_azi(self):
        self.assertIn("Azi", self._titluri("azi"))
        self.assertNotIn("Peste 5 zile", self._titluri("azi"))

    def test_vedere_saptamana(self):
        titluri = self._titluri("saptamana")
        self.assertIn("Peste 5 zile", titluri)
        self.assertNotIn("Peste 20 de zile", titluri)

    def test_vedere_depasite(self):
        self.assertEqual(self._titluri("depasite"), {"Veche"})

    def test_vedere_necunoscuta_cade_pe_toate(self):
        self.assertEqual(len(self._titluri("altceva")), 4)

    def test_tema_realizata_nu_apare_in_vederi(self):
        self.veche.stare = Tema.Stare.REALIZATA
        self.veche.save()
        self.assertEqual(self._titluri("depasite"), set())


class ViewsTest(TestCase):
    def setUp(self):
        self.curs = Curs.objects.create(nume="Medii", profesor="Tușe Delia")
        self.tema = Tema.objects.create(
            curs=self.curs, titlu="Tema 1", deadline=timezone.now() + timedelta(days=1)
        )

    def test_acasa_se_incarca_si_are_progres(self):
        raspuns = self.client.get(reverse("acasa"))
        self.assertEqual(raspuns.status_code, 200)
        self.assertEqual(raspuns.context["procent"], 0)
        self.assertIn("salut", raspuns.context)

    def test_progres_pe_pagina_de_start(self):
        Tema.objects.create(curs=self.curs, titlu="Gata", deadline=timezone.now(), stare=Tema.Stare.REALIZATA)
        raspuns = self.client.get(reverse("acasa"))
        self.assertEqual(raspuns.context["procent"], 50)

    def test_bifeaza_comuta_starea(self):
        self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]))
        self.tema.refresh_from_db()
        self.assertEqual(self.tema.stare, Tema.Stare.REALIZATA)

        self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]))
        self.tema.refresh_from_db()
        self.assertEqual(self.tema.stare, Tema.Stare.DE_FACUT)

    def test_bifeaza_revine_la_pagina_de_unde_a_plecat(self):
        pagina = reverse("curs_detaliu", args=[self.curs.pk])
        raspuns = self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]), {"next": pagina})
        self.assertRedirects(raspuns, pagina)

    def test_notita_atasata_temei(self):
        self.client.post(reverse("notita_tema", args=[self.tema.pk]), {"text": "Reține API-ul"})
        self.assertEqual(self.tema.notite.count(), 1)
        self.assertEqual(Notita.objects.get().curs, self.curs)

    def test_notita_goala_nu_se_salveaza_si_revine_la_pagina(self):
        pagina = reverse("curs_detaliu", args=[self.curs.pk])
        raspuns = self.client.post(reverse("notita_curs", args=[self.curs.pk]), {"text": "   ", "next": pagina})
        self.assertEqual(Notita.objects.count(), 0)
        self.assertRedirects(raspuns, pagina)

    def test_notita_stearsa_revine_la_pagina(self):
        notita = Notita.objects.create(curs=self.curs, text="De șters")
        pagina = reverse("tema_detaliu", args=[self.tema.pk])
        raspuns = self.client.post(reverse("notita_sterge", args=[notita.pk]), {"next": pagina})
        self.assertFalse(Notita.objects.exists())
        self.assertRedirects(raspuns, pagina)

    def test_next_extern_e_ignorat(self):
        raspuns = self.client.post(reverse("tema_bifeaza", args=[self.tema.pk]), {"next": "https://exemplu.ro/"})
        self.assertRedirects(raspuns, reverse("acasa"))

    def test_creare_tema_din_formular(self):
        self.client.post(reverse("tema_nou"), {
            "curs": self.curs.pk,
            "titlu": "Temă nouă",
            "descriere": "",
            "deadline": "2030-01-10T12:00",
            "stare": Tema.Stare.DE_FACUT,
        })
        self.assertTrue(Tema.objects.filter(titlu="Temă nouă").exists())

    def test_formular_tema_cu_deadline_gresit_nu_da_eroare(self):
        raspuns = self.client.post(reverse("tema_nou"), {
            "curs": self.curs.pk, "titlu": "Greșită", "deadline": "nu-e-data", "stare": Tema.Stare.DE_FACUT,
        })
        self.assertEqual(raspuns.status_code, 200)
        self.assertFalse(Tema.objects.filter(titlu="Greșită").exists())

    def test_creare_curs_cu_orar(self):
        self.client.post(reverse("curs_nou"), {
            "nume": "Python", "profesor": "Lect. Tușe", "zi": "marti", "ora": "10:00",
        })
        curs = Curs.objects.get(nume="Python")
        self.assertEqual(curs.zi, "marti")
        self.assertEqual(curs.ora, time(10, 0))

    def test_editare_curs(self):
        self.client.post(reverse("curs_editeaza", args=[self.curs.pk]), {"nume": "Medii nou", "profesor": ""})
        self.curs.refresh_from_db()
        self.assertEqual(self.curs.nume, "Medii nou")

    def test_stergere_curs_sterge_temele(self):
        self.client.post(reverse("curs_sterge", args=[self.curs.pk]))
        self.assertFalse(Curs.objects.exists())
        self.assertFalse(Tema.objects.exists())

    def test_stergere_tema(self):
        raspuns = self.client.post(reverse("tema_sterge", args=[self.tema.pk]))
        self.assertFalse(Tema.objects.exists())
        self.assertRedirects(raspuns, reverse("curs_detaliu", args=[self.curs.pk]))

    def test_metoda_get_pe_stergere_e_respinsa(self):
        raspuns = self.client.get(reverse("tema_sterge", args=[self.tema.pk]))
        self.assertEqual(raspuns.status_code, 405)
        self.assertTrue(Tema.objects.exists())

    def test_pagina_inexistenta_da_404(self):
        self.assertEqual(self.client.get(reverse("curs_detaliu", args=[9999])).status_code, 404)
        self.assertEqual(self.client.get(reverse("tema_detaliu", args=[9999])).status_code, 404)


class IntegrareTest(TestCase):
    """Test de integrare: creezi curs, temă și notiță, verifici în toate paginile."""

    def test_flux_complet(self):
        # 1. creezi un curs cu orar
        self.client.post(reverse("curs_nou"), {"nume": "Git", "profesor": "Lect.", "zi": "joi", "ora": "12:00"})
        curs = Curs.objects.get(nume="Git")

        # 2. adaugi o temă cu deadline în 2 zile
        deadline = (timezone.now() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
        self.client.post(reverse("tema_nou_curs", args=[curs.pk]), {
            "curs": curs.pk, "titlu": "Ramuri", "descriere": "merge", "deadline": deadline,
            "stare": Tema.Stare.DE_FACUT,
        })
        tema = Tema.objects.get(titlu="Ramuri")

        # 3. adaugi o notiță la temă și una la curs
        self.client.post(reverse("notita_tema", args=[tema.pk]), {"text": "rebase vs merge"})
        self.client.post(reverse("notita_curs", args=[curs.pk]), {"text": "Profesorul a spus..."})

        # 4. bifezi tema
        self.client.post(reverse("tema_bifeaza", args=[tema.pk]))
        tema.refresh_from_db()
        self.assertEqual(tema.stare, Tema.Stare.REALIZATA)

        # 5. toate paginile principale se încarcă
        for nume, args in [
            ("acasa", []), ("curs_lista", []), ("curs_detaliu", [curs.pk]),
            ("curs_editeaza", [curs.pk]), ("teme_lista", []), ("tema_detaliu", [tema.pk]),
            ("tema_editeaza", [tema.pk]), ("tema_nou", []), ("tema_nou_curs", [curs.pk]), ("curs_nou", []),
        ]:
            with self.subTest(pagina=nume):
                self.assertEqual(self.client.get(reverse(nume, args=args)).status_code, 200)

        # 6. notițele apar în pagina temei și a cursului
        self.assertContains(self.client.get(reverse("tema_detaliu", args=[tema.pk])), "rebase vs merge")
        self.assertContains(self.client.get(reverse("curs_detaliu", args=[curs.pk])), "Profesorul a spus")
        self.assertContains(self.client.get(reverse("curs_lista")), "Joi, 12:00")


class CalendarTest(TestCase):
    def test_zilele_cu_deadline_pentru_calendar(self):
        curs = Curs.objects.create(nume="Calendar")
        deadline = timezone.now() + timedelta(days=4)
        Tema.objects.create(curs=curs, titlu="X", deadline=deadline)
        zile = deadline_zile(None)["zile_cu_deadline"]
        self.assertIn(timezone.localtime(deadline).date().isoformat(), zile)

    def test_fara_teme_lista_goala(self):
        self.assertEqual(deadline_zile(None)["zile_cu_deadline"], [])


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(prefix="organizator-test-"))
class MaterialeTest(TestCase):
    """Încărcarea, validarea și ștergerea materialelor de curs."""

    @classmethod
    def tearDownClass(cls):
        from django.conf import settings
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.curs = Curs.objects.create(nume="Medii")

    def _fisier(self, nume, continut=b"%PDF-1.4 test"):
        return SimpleUploadedFile(nume, continut)

    def test_incarcare_pdf(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("curs-1.pdf")})
        material = Material.objects.get()
        self.assertEqual(material.curs, self.curs)
        self.assertEqual(material.nume_afisare, "curs-1.pdf")
        self.assertEqual(material.extensie, "PDF")
        self.assertTrue(material.fisier.storage.exists(material.fisier.name))

    def test_incarcare_powerpoint(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("prezentare.pptx")})
        self.assertEqual(Material.objects.get().extensie, "PPTX")

    def test_tip_nepermis_este_respins(self):
        raspuns = self.client.post(reverse("material_nou", args=[self.curs.pk]),
                                   {"fisier": self._fisier("virus.exe")}, follow=True)
        self.assertFalse(Material.objects.exists())
        self.assertContains(raspuns, "Tip de fișier nepermis")

    def test_fara_fisier_nu_da_eroare(self):
        raspuns = self.client.post(reverse("material_nou", args=[self.curs.pk]), {}, follow=True)
        self.assertEqual(raspuns.status_code, 200)
        self.assertFalse(Material.objects.exists())

    def test_pagina_cursului_arata_materialul(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("curs-2.pdf")})
        self.assertContains(self.client.get(reverse("curs_detaliu", args=[self.curs.pk])), "curs-2.pdf")

    def test_pdf_are_previzualizare(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("curs-3.pdf")})
        raspuns = self.client.get(reverse("curs_detaliu", args=[self.curs.pk]))
        self.assertContains(raspuns, "<iframe")
        self.assertNotContains(raspuns, "disponibilă doar pentru PDF")

    def test_powerpoint_are_nota_in_loc_de_previzualizare(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("prezentare.pptx")})
        raspuns = self.client.get(reverse("curs_detaliu", args=[self.curs.pk]))
        self.assertNotContains(raspuns, "<iframe")
        self.assertContains(raspuns, "disponibilă doar pentru PDF")

    def test_stergere_material_sterge_si_fisierul(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("de-sters.pdf")})
        material = Material.objects.get()
        cale = material.fisier.path
        raspuns = self.client.post(reverse("material_sterge", args=[material.pk]))
        self.assertFalse(Material.objects.exists())
        self.assertFalse(os.path.exists(cale))
        self.assertRedirects(raspuns, reverse("curs_detaliu", args=[self.curs.pk]))

    def test_stergerea_cursului_sterge_materialele_si_fisierele(self):
        self.client.post(reverse("material_nou", args=[self.curs.pk]),
                         {"fisier": self._fisier("x.pdf")})
        cale = Material.objects.get().fisier.path
        self.client.post(reverse("curs_sterge", args=[self.curs.pk]))
        self.assertFalse(Material.objects.exists())
        self.assertFalse(os.path.exists(cale))
