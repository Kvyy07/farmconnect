# FarmConnect

A farmer-to-consumer marketplace built with Django.

Live demo: https://kvyy07.pythonanywhere.com

## Features
- Farmer and customer registration and login
- Add, edit and delete products with photos
- Search by crop or village
- Order placing and order status tracking
- Farmer sales dashboard
- Price suggestion demo using scikit-learn (made-up sample data)

## Tech stack
Python, Django, SQLite, Bootstrap, scikit-learn

## Run locally (Windows)
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python manage.py migrate
    .venv\Scripts\python manage.py runserver

## Limitations
No online payments or delivery tracking.
