import json
from datetime import timedelta
from django import forms
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from .booking import free_slots, label
from .models import Appointment, Barber, GalleryImage, Service

def index(request):
    today = timezone.localdate()
    return render(request, "shop/index.html", {"shop": settings.SHOP,
        "services": Service.objects.filter(active=True), "barbers": Barber.objects.filter(active=True),
        "gallery": GalleryImage.objects.all(), "today": today.isoformat(),
        "max_date": (today + timedelta(days=settings.BOOKING_HORIZON_DAYS)).isoformat()})

class BookingForm(forms.Form):
    service = forms.ModelChoiceField(Service.objects.filter(active=True))
    barber = forms.ModelChoiceField(Barber.objects.filter(active=True), required=False)
    date = forms.DateField()
    time = forms.TimeField(input_formats=["%H:%M"])
    name = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=30, min_length=7)
    email = forms.EmailField(required=False)
    def clean_date(self):
        d = self.cleaned_data["date"]; today = timezone.localdate()
        if d < today or d > today + timedelta(days=settings.BOOKING_HORIZON_DAYS):
            raise forms.ValidationError("Please choose a date within the booking window.")
        return d

@require_GET
def slots(request):
    f = BookingForm({"service": request.GET.get("service"), "barber": request.GET.get("barber") or "",
        "date": request.GET.get("date"), "time": "00:00", "name": "x", "phone": "0000000"})
    if not f.is_valid():
        return JsonResponse({"slots": [], "message": "Please choose a service and a valid date."})
    c = f.cleaned_data
    result = free_slots(c["date"], c["service"], c["barber"])
    msg = "" if result else ("Closed that day. Please choose another date." if not settings.SHOP_HOURS.get(c["date"].weekday()) else "Fully booked. Try another day or barber.")
    return JsonResponse({"slots": [{"value": f"{m // 60:02d}:{m % 60:02d}", "label": label(m)} for m in result], "message": msg})

@require_POST
def book(request):
    try: data = json.loads(request.body)
    except ValueError: data = request.POST
    f = BookingForm(data)
    if not f.is_valid():
        return JsonResponse({"errors": [e for errs in f.errors.values() for e in errs]}, status=400)
    c = f.cleaned_data; m = c["time"].hour * 60 + c["time"].minute
    with transaction.atomic():
        options = free_slots(c["date"], c["service"], c["barber"]).get(m)
        if not options:
            return JsonResponse({"errors": ["Sorry, that time was just taken. Please pick another."]}, status=409)
        a = Appointment.objects.create(service=c["service"], barber=options[0], date=c["date"], start=c["time"],
                                       name=c["name"], phone=c["phone"], email=c["email"])
    when = f"{a.date:%A, %B %d} at {label(m)}"
    body = f"{a.service.name} with {a.barber.name}, {when}.\nName: {a.name}\nPhone: {a.phone}"
    try:
        send_mail(f"New booking: {a.name}, {when}", body, None, [settings.SHOP["email"]])
        if a.email:
            send_mail(f"{settings.SHOP['name']}: request received", f"Hi {a.name},\n\nWe’ve received your request for {body}\n\nWe’ll confirm shortly.\n", None, [a.email])
    except Exception:
        pass
    return JsonResponse({"message": f"Thank you, {a.name}. We’ve noted {a.service.name} with {a.barber.name}, {when}. We’ll text {a.phone} to confirm."})
