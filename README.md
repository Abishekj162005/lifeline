# 🩸 LifeLine

**A blood bank management platform connecting donors, hospitals and blood bank staff.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?logo=supabase&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?logo=tailwindcss&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed_on-Vercel-000000?logo=vercel)

**[Live demo](https://lifeline-rust-eta.vercel.app/)** (open **Log in** and pick a demo role, no sign up needed)

## Features

| Role | What they can do |
|---|---|
| 🧑‍⚕️ Blood bank staff | Manage blood bags, approve requests, run camps, view analytics |
| 🏥 Hospital | Check stock, raise normal or urgent requests, track status |
| 🙋 Donor | Book camp slots, view history, get certificates |

- **Smart matching:** picks ABO/Rh compatible bags, exact group first, then oldest
- **Bag tracking:** testing, available, issued and expired states, with a QR code for each bag
- **Urgent alerts:** shown to staff and compatible donors
- **Donation camps:** map view with place search
- **Analytics:** stock, demand and bag status charts
- **Dark and light mode**

## How it works

```mermaid
flowchart LR
    A[Donor books a camp] --> B[Donation recorded]
    B --> C[Bag tested]
    C --> D[Inventory]
    E[Hospital request] --> F[Staff approval]
    D --> F
    F --> G[Compatible bags issued]
```

## Screenshots

<!-- Add images to a "screenshots" folder, then remove these comment markers
![Home](screenshots/home.png)
![Dashboard](screenshots/dashboard.png)
![Analytics](screenshots/analytics.png)
-->

## Run locally

```bash
git clone https://github.com/Abishekj162005/lifeline.git
cd lifeline
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Without a `DATABASE_URL`, the app uses a local SQLite database.

## Environment variables

| Name | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `0` in production |
| `DEMO` | `1` enables demo logins |

## Note

This is a learning project using made-up data. Matching covers red cell ABO/Rh only, and the 90-day donation gap is simplified. It is not for clinical use.

## Author

**Abishek J** ([@Abishekj162005](https://github.com/Abishekj162005))
