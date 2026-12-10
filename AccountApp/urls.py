from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Partie IV : vues fonctions
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),
    path('medecins/fbv/', views.ListMedecinFBV, name='liste_medecins_fbv'),
    path('medecins/<int:doctor_id>/', views.DetailMedecin, name='detail_medecin'),

    # Partie V : vues génériques
    path('medecins/', views.ListMedecin.as_view(), name='liste_medecins'),
    path('patients/', views.ListPatient.as_view(), name='liste_patients'),
    path('patients/<int:patient_id>/rdv/', views.MesRdv, name='mes_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/modifier/', views.UpdateRdv.as_view(), name='update_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/annuler/', views.annuler_rdv, name='annuler_rdv'),
    path('patients/<int:patient_id>/rdv/<int:pk>/supprimer/', views.DeleteRdv.as_view(), name='delete_rdv'),
    path('login/', auth_views.LoginView.as_view(template_name='AccountApp/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
