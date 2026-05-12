from datetime import date

from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .models import Equipment, RentalApplication


def home(request: HttpRequest) -> HttpResponse:
    equipment = Equipment.objects.all()[:4]
    return render(request, "home.html", {"equipment": equipment})


def equipment_list(request: HttpRequest) -> HttpResponse:
    equipment = Equipment.objects.all()
    return render(request, "equipment_list.html", {"equipment": equipment})


def equipment_detail(request: HttpRequest, equipment_id: int) -> HttpResponse:
    equip = get_object_or_404(Equipment, id=equipment_id)
    return render(request, "equipment_detail.html", {"equip": equip})


def thanks(request: HttpRequest) -> HttpResponse:
    equipment_id = request.GET.get("equipment_id")
    start_date = request.GET.get("start_date")
    rent_days = request.GET.get("rent_days")

    equip = get_object_or_404(Equipment, id=equipment_id)

    return render(
        request,
        "thanks.html",
        {
            "equipment": equip,
            "start_date": start_date,
            "rent_days": rent_days,
        },
    )


@require_http_methods(["GET", "POST"])
def apply_rent(request: HttpRequest, equipment_id: int) -> HttpResponse:
    equip = get_object_or_404(Equipment, id=equipment_id)

    if request.method == "GET":
        today = date.today().isoformat()
        return render(request, "apply.html", {"equipment": equip, "today": today})

    full_name = request.POST.get("full_name", "").strip()
    phone = request.POST.get("phone", "").strip()
    rent_days_raw = request.POST.get("rent_days", "").strip()
    start_date_raw = request.POST.get("start_date", "").strip()
    comment = request.POST.get("comment", "").strip()

    errors = []

    if not full_name:
        errors.append("Введите имя и фамилию.")
    if not phone:
        errors.append("Введите телефон.")

    try:
        rent_days = int(rent_days_raw)
        if rent_days <= 0:
            errors.append("Количество дней должно быть больше 0.")
    except ValueError:
        errors.append("Количество дней указано неверно.")

    try:
        start_date = date.fromisoformat(start_date_raw)
        if start_date < date.today():
            errors.append("Дата начала не может быть раньше сегодняшней.")
    except ValueError:
        errors.append("Дата начала указана неверно.")

    if errors:
        today = date.today().isoformat()
        return render(
            request,
            "apply.html",
            {
                "equipment": equip,
                "errors": errors,
                "form": {
                    "full_name": full_name,
                    "phone": phone,
                    "rent_days": rent_days_raw,
                    "start_date": start_date_raw,
                    "comment": comment,
                },
                "today": today,
            },
            status=400,
        )

    RentalApplication.objects.create(
        equipment=equip,
        full_name=full_name,
        phone=phone,
        rent_days=rent_days,
        start_date=start_date,
        comment=comment,
    )

    return redirect(
        f"/thanks?equipment_id={equip.id}&start_date={start_date.isoformat()}&rent_days={rent_days}"
    )

def about(request: HttpRequest) -> HttpResponse:
    return render(request, "about.html")

def contacts(request: HttpRequest) -> HttpResponse:
    return render(request, "contacts.html")

def services(request: HttpRequest) -> HttpResponse:
    return render(request, "services.html")

def how(request: HttpRequest) -> HttpResponse:
    return render(request, "how.html")

def faq(request: HttpRequest) -> HttpResponse:
    return render(request, "faq.html")

def status(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
    else:
        phone = request.GET.get("phone", "").strip()

    context = {"phone": phone}

    if phone:
        application = (
            RentalApplication.objects.select_related("equipment")
            .filter(phone=phone)
            .order_by("-created_at")
            .first()
        )
        if application is None:
            context["error"] = "Заявка с таким телефоном не найдена."
            context["application"] = None
        else:
            context["application"] = application
    return render(request, "status.html", context)
