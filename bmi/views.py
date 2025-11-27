from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import BMIRecord


def bmi_calculator(request):
    context = {}

    # Création d'un nouvel enregistrement
    if request.method == "POST" and request.POST.get("action") == "create":
        name = request.POST.get("name", "").strip()
        weight = request.POST.get("weight")
        height = request.POST.get("height")
        phone = request.POST.get("phone", "").strip()
        age = request.POST.get("age")
        gender = request.POST.get("gender")
        blood_pressure = request.POST.get("blood_pressure", "").strip()
        glucose = request.POST.get("glucose")
        is_fasting = request.POST.get("is_fasting") == "on"

        try:
            weight_val = float(weight)
            height_val = float(height)
            age_val = int(age) if age else None
            glucose_val = float(glucose) if glucose else None
        except (TypeError, ValueError):
            context["error"] = "Merci de saisir des valeurs numériques valides."
        else:
            if height_val <= 0 or weight_val <= 0:
                context["error"] = "Le poids et la taille doivent être strictement positifs."
            else:
                bmi = weight_val / (height_val ** 2)
                record = BMIRecord.objects.create(
                    name=name,
                    weight_kg=weight_val,
                    height_m=height_val,
                    bmi=bmi,
                    phone=phone,
                    age=age_val,
                    gender=gender,
                    blood_pressure=blood_pressure,
                    glucose=glucose_val,
                    is_fasting=is_fasting,
                    created_at=timezone.now(),
                )
                # Generate and save recommendations
                recommendations_list = record.get_recommendation()
                record.recommendations = "\n".join(recommendations_list)
                record.save()
                
                context["result"] = record
                context["recommendations"] = recommendations_list

    # Filtres sur l'historique (GET)
    name_filter = request.GET.get("name", "").strip()
    min_bmi = request.GET.get("min_bmi", "").strip()
    max_bmi = request.GET.get("max_bmi", "").strip()

    history_qs = BMIRecord.objects.all()
    if name_filter:
        history_qs = history_qs.filter(name__icontains=name_filter)
    try:
        if min_bmi:
            history_qs = history_qs.filter(bmi__gte=float(min_bmi))
    except ValueError:
        pass
    try:
        if max_bmi:
            history_qs = history_qs.filter(bmi__lte=float(max_bmi))
    except ValueError:
        pass

    history_qs = history_qs.order_by("-created_at")

    paginator = Paginator(history_qs, 10)  # 10 éléments par page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context["history"] = page_obj.object_list
    context["page_obj"] = page_obj
    context["filters"] = {
        "name": name_filter,
        "min_bmi": min_bmi,
        "max_bmi": max_bmi,
    }

    return render(request, "bmi/index.html", context)


def bmi_info(request):
    return render(request, "bmi/info.html")


def delete_record(request, pk: int):
    if request.method == "POST":
        BMIRecord.objects.filter(pk=pk).delete()
    return redirect("bmi_calculator")


def clear_history(request):
    if request.method == "POST":
        BMIRecord.objects.all().delete()
    return redirect("bmi_calculator")
