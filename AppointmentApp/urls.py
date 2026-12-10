from django.urls import path, re_path

from . import views

urlpatterns = [
    # Partie V : CRUD AppointmentApp
    path('', views.ListRdv.as_view(), name='liste_rdv'),
    path('detail/<int:pk>/', views.RdvDetailView.as_view(), name='rdv_detail'),
    path('<int:patient_id>/nouveau/', views.PrendreRdv.as_view(), name='prendre_rdv'),

    # Partie IV : liste selon le statut (re_path + regex)
    re_path(r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
            views.rdv_par_statut, name='rdv_par_statut'),

    # Partie IV : détail d'un rendez-vous d'un patient
    path('<int:patient_id>/<int:rdv_id>/', views.DetailRdv, name='detail_rdv'),
]
