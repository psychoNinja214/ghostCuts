from django.db import models

class Service(models.Model):
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=160, blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    duration = models.PositiveIntegerField(help_text="Minutes", default=30)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta: ordering = ["order", "name"]
    def __str__(self): return self.name

class Barber(models.Model):
    name = models.CharField(max_length=80)
    role = models.CharField(max_length=80, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="barbers/", blank=True)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta: ordering = ["order", "name"]
    def __str__(self): return self.name

class GalleryImage(models.Model):
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=80, blank=True)
    order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ["order", "id"]
    def __str__(self): return self.caption or f"Image {self.pk}"

class Appointment(models.Model):
    STATUS = [("pending", "Pending"), ("confirmed", "Confirmed"), ("cancelled", "Cancelled")]
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    barber = models.ForeignKey(Barber, on_delete=models.PROTECT)
    date = models.DateField()
    start = models.TimeField()
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["date", "start"]
    @property
    def start_min(self): return self.start.hour * 60 + self.start.minute
    def __str__(self): return f"{self.name} · {self.date} {self.start:%H:%M} · {self.barber}"
