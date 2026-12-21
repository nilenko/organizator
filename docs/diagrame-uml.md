# Diagrame UML — Organizator

Diagramele sunt scrise în PlantUML. Pentru a le vedea: extensia „PlantUML” în VS Code
(apasă Alt+D cu fișierul deschis) sau lipește codul pe <https://www.plantuml.com/plantuml>.

## 1. Diagrama de cazuri de utilizare

```plantuml
@startuml
left to right direction
skinparam packageStyle rectangle

actor Student

rectangle "Organizator" {
  usecase "Adaugă curs (cu zi și oră)" as UC1
  usecase "Editează sau șterge curs" as UC2
  usecase "Adaugă temă cu deadline" as UC3
  usecase "Bifează tema ca realizată" as UC4
  usecase "Scrie notiță la temă sau curs" as UC5
  usecase "Șterge notiță" as UC6
  usecase "Vezi deadline-urile:\nazi, 7 zile, depășite" as UC7
  usecase "Filtrează teme după curs și stare" as UC8
  usecase "Deschide calendarul cu deadline-uri" as UC9
}

Student --> UC1
Student --> UC2
Student --> UC3
Student --> UC4
Student --> UC5
Student --> UC6
Student --> UC7
Student --> UC8
Student --> UC9
@enduml
```

**Descriere pe scurt:**

| Caz de utilizare | Actor | Rezultat |
|---|---|---|
| Adaugă curs | Student | Cursul apare în lista „Cursuri” cu profesorul și orarul |
| Adaugă temă cu deadline | Student | Tema apare în pagina cursului și, dacă e urgentă, pe pagina de start |
| Bifează tema | Student | Starea devine „Realizată”; se actualizează procentul de pe pagina de start |
| Scrie notiță | Student | Notița apare sub temă sau sub curs, cu data creării |
| Vezi deadline-urile | Student | Liste filtrate: azi, următoarele 7 zile, depășite |
| Deschide calendarul | Student | Calendarul lunii, cu bulină în zilele care au deadline |

## 2. Diagrama de clase

```plantuml
@startuml
hide empty members
skinparam classAttributeIconSize 0

class Curs {
  + nume : str
  + profesor : str
  + zi : str
  + ora : time
  + orar : str
}

class Tema {
  + titlu : str
  + descriere : str
  + deadline : datetime
  + stare : Stare
  + depasita : bool
  + aproape : bool
}

class Notita {
  + text : str
  + creata_la : datetime
}

enum Stare {
  DE_FACUT
  IN_LUCRU
  REALIZATA
}

Curs "1" *-- "0..*" Tema : conține
Curs "1" *-- "0..*" Notita : are
Tema "1" *-- "0..*" Notita : are
Tema --> Stare : are stare
@enduml
```

**Reguli din model:**

- O temă aparține unui singur curs. Ștergerea cursului șterge și temele lui (`CASCADE`).
- O notiță aparține fie unui curs, fie unei teme (sau ambelor, dacă e scrisă la temă).
- `depasita` este adevărat când deadline-ul a trecut și tema nu e realizată.
- `aproape` este adevărat când deadline-ul e în următoarele 3 zile și tema nu e realizată.

## 3. Structura pe module

| Modul | Rol |
|---|---|
| `cursuri/models.py` | Modelele `Curs`, `Tema`, `Notita` |
| `cursuri/forms.py` | Formularele pentru curs, temă și notiță |
| `cursuri/views.py` | Logica paginilor: lista, detaliul, filtrele, bifa |
| `cursuri/urls.py` | Adresele paginilor |
| `cursuri/context_processors.py` | Lista zilelor cu deadline, pentru calendarul din bara de sus |
| `cursuri/templates/` | Paginile HTML |
| `cursuri/tests.py` | Teste unitare și de integrare |
