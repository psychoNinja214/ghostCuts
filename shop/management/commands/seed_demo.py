from django.core.management.base import BaseCommand
from shop.models import Barber, Service

class Command(BaseCommand):
    help = "Load demo services and barbers"
    def handle(self, *a, **k):
        S = [("Signature Haircut","Consultation, cut, hot towel and styling.",45,45),("Skin Fade","Tight blend with razor finish.",40,40),
             ("Beard Sculpt","Shape, line-up and conditioning oil.",30,25),("Hot Towel Shave","Straight razor, two towels, balm.",50,45),
             ("Cut & Beard","The full works, one chair.",70,75),("Junior Cut","Ages 12 and under.",28,30),
             ("Scissor Cut","Longer styles, shear-only work.",55,50),("Brow & Neck Tidy","Quick clean-up between cuts.",15,10)]
        for i, (n, d, p, m) in enumerate(S): Service.objects.get_or_create(name=n, defaults=dict(description=d, price=p, duration=m, order=i))
        B = [("Marcus Reed","Master Barber · 15 yrs","Precision fades and tapers. Known for sharp lines and patient consultations."),
             ("Elena Voss","Shears & Texture · 9 yrs","Scissor work, longer styles and textured crops with a modern edge."),
             ("Theo Park","Shave Specialist · 7 yrs","Straight-razor shaves, beard sculpting and the full hot-towel ritual.")]
        for i, (n, r, b) in enumerate(B): Barber.objects.get_or_create(name=n, defaults=dict(role=r, bio=b, order=i))
        self.stdout.write("Demo data loaded.")
