from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView

from AccountApp.models import Patient
from .models import Appointment

# Correspondance « morceau d'URL » -> valeur stockée en base
STATUTS = {
    "en-attente": Appointment.Status.PENDING,
    "confirme": Appointment.Status.CONFIRMED,
    "annule": Appointment.Status.CANCELLED,
}


# ---------------------------------------------------------------- Partie IV

def rdv_par_statut(request, status):
    # `status` vient du groupe nommé (?P<status>...) de la regex
    statut = STATUTS[status]
    rdvs = (Appointment.objects.filter(status=statut)
            .select_related("doctor", "patient")
            .order_by("appointment_date"))
    context = {"rdvs": rdvs, "titre": f"Rendez-vous : {statut.label}"}
    return render(request, "AppointmentApp/appointment_list.html", context)


def DetailRdv(request, patient_id, rdv_id):
    # Http404 si le rendez-vous n'existe pas OU n'appartient pas à ce patient
    rdv = get_object_or_404(Appointment, pk=rdv_id, patient_id=patient_id)
    return render(request, "AppointmentApp/detail_rdv.html", {"rdv": rdv})


# ----------------------------------------------------------------- Partie V

class ListRdv(ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_list.html"
    context_object_name = "rdvs"
    queryset = Appointment.objects.select_related("doctor", "patient").order_by("appointment_date")
    extra_context = {"titre": "Tous les rendez-vous"}


class RdvDetailView(DetailView):
    model = Appointment
    template_name = "AppointmentApp/detail_rdv.html"   # même gabarit que DetailRdv
    context_object_name = "rdv"


class PrendreRdv(CreateView):
    model = Appointment
    fields = ["doctor", "appointment_date", "reason"]
    # gabarit par défaut : AppointmentApp/appointment_form.html

    def dispatch(self, request, *args, **kwargs):
        # 404 si le patient de l'URL n'existe pas
        self.patient = get_object_or_404(Patient, pk=kwargs["patient_id"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient                    # le patient vient de l'URL
        form.instance.status = Appointment.Status.PENDING       # statut « En attente »
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.patient.pk])
