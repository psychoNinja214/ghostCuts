from django.conf import settings
from django.utils import timezone
from .models import Appointment, Barber

def free_slots(day, service, barber=None):
    """Return {start_minute: [available barbers]} for the day."""
    today = timezone.localdate()
    hrs = settings.SHOP_HOURS.get(day.weekday())
    if not hrs or day < today: return {}
    open_m, close_m = hrs[0] * 60, hrs[1] * 60
    barbers = [barber] if barber else list(Barber.objects.filter(active=True))
    busy = {b.id: [] for b in barbers}
    for a in Appointment.objects.filter(date=day, barber__in=barbers).exclude(status="cancelled").select_related("service"):
        busy[a.barber_id].append((a.start_min, a.start_min + a.service.duration))
    now = timezone.localtime(); now_m = now.hour * 60 + now.minute
    out = {}
    for m in range(open_m, close_m - service.duration + 1, settings.SLOT_STEP_MIN):
        if day == today and m <= now_m: continue
        free = [b for b in barbers if not any(m < e and m + service.duration > s for s, e in busy[b.id])]
        if free: out[m] = free
    return out

def label(m):
    h, mi = divmod(m, 60)
    return f"{(h + 11) % 12 + 1}:{mi:02d} {'AM' if h < 12 else 'PM'}"
