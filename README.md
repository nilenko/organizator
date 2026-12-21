# Organizator — cursuri și teme

Aplicație web (Django + SQLite) pentru organizarea cursurilor, a temelor cu deadline și a notițelor.
Proiect pentru cursul „Medii și instrumente de programare”.

## Funcționalități

- **Cursuri:** nume, profesor, ziua și ora cursului.
- **Teme:** titlu, descriere, deadline (dată și oră), stare (de făcut, în lucru, realizată). Bifa marchează tema ca realizată.
- **Notițe:** text liber la o temă sau la un curs, cu data creării.
- **Materiale de curs:** încărcare de PDF, PowerPoint (.ppt, .pptx) sau Word (.doc, .docx), max. 20 MB, din pagina cursului.
- **Deadline-uri:** pagina de start arată temele urgente (depășite sau în următoarele 3 zile) și procentul de teme realizate.
- **Vederi rapide:** azi, următoarele 7 zile, depășite. Filtre după curs și stare.
- **Calendar:** click pe data și ora din bara de sus. Zilele cu deadline au o bulină.

## Pornire

```bash
# 1. activează mediul virtual (din folderul proiectului)
source .venv/bin/activate

# 2. instalează Django (o singură dată)
pip install django

# 3. creează tabelele în baza de date
python manage.py migrate

# 4. pornește serverul
python manage.py runserver
```

Apoi deschide <http://127.0.0.1:8000/> în browser.

## Teste

```bash
python manage.py test cursuri -v 2
```

Testele sunt în `cursuri/tests.py`:

| Clasă | Tip | Ce verifică |
|---|---|---|
| `ModeleTest` | unitar | depășit, aproape de deadline, realizată, orarul cursului |
| `FiltrareTest` | unitar | vederile „azi”, „următoarele 7 zile”, „depășite” |
| `ViewsTest` | integrare pe HTTP | bifa, notițele, formularele, ștergerile, redirecționările |
| `IntegrareTest` | integrare | flux complet: curs → temă → notiță → bifă → toate paginile |
| `CalendarTest` | unitar | zilele cu deadline trimise către calendar |

## Depanare cu IDE-ul (VS Code)

1. Deschide folderul `Medii` în VS Code și alege interpretorul `.venv/bin/python`.
2. Deschide `cursuri/views.py` și pune un **breakpoint** (clic în marginea din stânga) pe linia `tema.stare = ...` din funcția `tema_bifeaza`.
3. Apasă **F5** și alege „Python: Django”, sau pornește serverul din meniul „Run and Debug”.
4. În browser, apasă bifa unei teme. VS Code se oprește la breakpoint.
5. Folosește **F10** (pas peste), **F11** (pas în), **Variables** și **Watch** (de exemplu `tema.stare`) ca să vezi valorile.

## Structura proiectului

```
organizator/        setările proiectului Django
cursuri/            aplicația: modele, formulare, vederi, teste
  templates/        paginile HTML
  static/           CSS și imaginile pentru stickere
media/              materialele de curs încărcate (se creează automat)
docs/diagrame-uml.md  diagrama de cazuri de utilizare și de clase
```

## Git

Proiectul are ramuri pentru fiecare funcționalitate:

- `main`: versiunea finală.
- `feature/orar-si-vederi`: orarul cursului, vederile rapide, testele de integrare.
- `feature/design-limestone`: paleta de culori, pagina de start, meniul și calendarul.
- `feature/documentare`: diagramele UML și README.

Istoricul se vede cu `git log --oneline --graph --all`.
