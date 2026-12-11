from django.urls import path
from . import views
urlpatterns = [path("", views.index, name="index"), path("api/slots/", views.slots, name="slots"), path("api/book/", views.book, name="book")]
