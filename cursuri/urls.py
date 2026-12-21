from django.urls import path

from . import views

urlpatterns = [
    path("", views.acasa, name="acasa"),

    path("cursuri/", views.curs_lista, name="curs_lista"),
    path("cursuri/nou/", views.curs_nou, name="curs_nou"),
    path("cursuri/<int:pk>/", views.curs_detaliu, name="curs_detaliu"),
    path("cursuri/<int:pk>/editeaza/", views.curs_editeaza, name="curs_editeaza"),
    path("cursuri/<int:pk>/sterge/", views.curs_sterge, name="curs_sterge"),
    path("cursuri/<int:curs_pk>/notite/", views.notita_nou, name="notita_curs"),
    path("cursuri/<int:curs_pk>/teme/nou/", views.tema_nou, name="tema_nou_curs"),

    path("teme/", views.teme_lista, name="teme_lista"),
    path("teme/nou/", views.tema_nou, name="tema_nou"),
    path("teme/<int:pk>/", views.tema_detaliu, name="tema_detaliu"),
    path("teme/<int:pk>/editeaza/", views.tema_editeaza, name="tema_editeaza"),
    path("teme/<int:pk>/sterge/", views.tema_sterge, name="tema_sterge"),
    path("teme/<int:pk>/bifeaza/", views.tema_bifeaza, name="tema_bifeaza"),
    path("teme/<int:tema_pk>/notite/", views.notita_nou, name="notita_tema"),

    path("notite/<int:pk>/sterge/", views.notita_sterge, name="notita_sterge"),

    path("cursuri/<int:curs_pk>/materiale/", views.material_nou, name="material_nou"),
    path("materiale/<int:pk>/sterge/", views.material_sterge, name="material_sterge"),
]
