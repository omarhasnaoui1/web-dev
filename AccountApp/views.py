from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, ListView, UpdateView

from AppointmentApp.models import Appointment
from .models import Doctor, Patient


# ---------------------------------------------------------------- Partie IV

def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


def ListMedecinFBV(request):
    """Version « fonction » de la liste des médecins (étape 3)."""
    medecins = Doctor.objects.all().order_by("username")
    context = {"medecins": medecins}
    return render(request, "AccountApp/medecin_list.html", context)


def DetailMedecin(request, doctor_id):
    # get_object_or_404 lève Http404 si le médecin n'existe pas
    medecin = get_object_or_404(Doctor, pk=doctor_id)
    rdvs = medecin.appointment_set.select_related("patient").order_by("appointment_date")
    patients = Patient.objects.filter(appointments__doctor=medecin).distinct().order_by("last_name")
    context = {"medecin": medecin, "rdvs": rdvs, "patients": patients}
    return render(request, "AccountApp/medecin_detail.html", context)


# ----------------------------------------------------------------- Partie V

class ListMedecin(ListView):
    """Réécriture de ListMedecin avec une vue générique (étape 8)."""
    model = Doctor
    template_name = "AccountApp/medecin_list.html"   # même gabarit que la partie IV
    context_object_name = "medecins"                  # même nom de variable
    queryset = Doctor.objects.all().order_by("username")


class ListPatient(ListView):
    model = Patient
    template_name = "AccountApp/patient_list.html"
    context_object_name = "patients"
    ordering = ["last_name", "first_name"]


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = (Appointment.objects.filter(patient=patient)
            .select_related("doctor")
            .order_by("appointment_date"))
    return render(request, "AccountApp/mes_rdv.html", {"patient": patient, "rdvs": rdvs})


class UpdateRdv(UpdateView):
    model = Appointment
    fields = ["appointment_date", "reason"]      # pas de "status" : le patient ne le modifie pas
    # Seuls les rendez-vous « En attente » sont modifiables (sinon 404)
    queryset = Appointment.objects.filter(status=Appointment.Status.PENDING)
    # gabarit par défaut : AppointmentApp/appointment_form.html

    def get_queryset(self):
        # en plus : le rendez-vous doit appartenir au patient de l'URL
        return super().get_queryset().filter(patient_id=self.kwargs["patient_id"])

    def form_valid(self, form):
        # "doctor" n'est pas dans le formulaire : Django ne vérifie donc pas
        # la contrainte (médecin, date) tout seul, on le fait ici.
        rdv = form.instance
        conflit = (Appointment.objects
                   .filter(doctor=rdv.doctor, appointment_date=rdv.appointment_date)
                   .exclude(pk=rdv.pk)
                   .exists())
        if conflit:
            form.add_error("appointment_date", "Ce médecin a déjà un rendez-vous à cette date.")
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.object.patient
        return context

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.kwargs["patient_id"]])


@require_POST
def annuler_rdv(request, patient_id, pk):
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    rdv.status = Appointment.Status.CANCELLED
    rdv.save()
    return redirect("mes_rdv", patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    success_url = reverse_lazy("liste_patients")
    # gabarit par défaut : AppointmentApp/appointment_confirm_delete.html

    def get_queryset(self):
        return super().get_queryset().filter(patient_id=self.kwargs["patient_id"])
