# Organizator – cursuri și teme

Aplicație Django pentru ținut evidența cursurilor, a temelor, a notițelor și a deadline-urilor.

## Pornire

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py runserver
```

Aplicația: http://127.0.0.1:8000/ · Admin: http://127.0.0.1:8000/admin/

## Teste

```bash
python manage.py test cursuri
```

## Structură

- `organizator/` – setările proiectului și rutele principale
- `cursuri/models.py` – Curs, Tema, Notita
- `cursuri/views.py`, `cursuri/urls.py` – logica și rutele
- `cursuri/templates/cursuri/` – pagini HTML
- `cursuri/static/cursuri/` – CSS și imagini (`img/`)

## Imagini pentru aspect

Pune fișierele în `cursuri/static/cursuri/img/`, de exemplu `hero.jpg`, și în `style.css` adaugă la `.hero`:

```css
background-image: url("../img/hero.jpg");
background-size: cover;
```
