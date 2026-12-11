# Ashgrove & Co. — Django barbershop site

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_demo          # demo services + barbers (optional)
    python manage.py createsuperuser
    python manage.py runserver

- Site: http://127.0.0.1:8000/   Admin: /admin/ (services, barbers + photos, gallery, appointments)
- Shop name/phone/email/address, opening hours, slot length: `barbershop/settings.py` (SHOP, SHOP_HOURS, SLOT_STEP_MIN)
- Availability is computed per barber from service duration, so double-booking is blocked; "No preference" auto-assigns a free barber.
- Emails print to the console; set EMAIL_HOST / EMAIL_USER / EMAIL_PASSWORD env vars for SMTP.
- Production: DJANGO_DEBUG=0, DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, DJANGO_CSRF_ORIGINS (https://yourdomain),
  `collectstatic`, run with gunicorn behind nginx, and serve /static/ and /media/ from nginx.
