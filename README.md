# ReMarket

A second-hand marketplace web application built with **Django 6.1.4**, custom email-based authentication, CRUD workflows, `post_save` signals, image uploads (`Pillow`), and `pytest` tests.

## Features
- **Email Authentication (`users`)**: Custom user login/registration via email, password change, and automatic `Profile` creation via `post_save` signal.
- **Marketplace CRUD (`marketplace`)**:
  - View **Active**, **Discounted**, and **Sold** listings with category filtering.
  - Create, edit, and delete listings with optional image uploads and discount price validation.
  - Buy active items (`SOLD` status + buyer assignment) and manage your listings in the **Dashboard**.
  - Automatic `ActivityLog` creation via `post_save` signal when a listing is created or sold.
- **Sample Data Command**: `python manage.py seed_listings` populates sample categories, tags, and listings.

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_listings
python manage.py runserver