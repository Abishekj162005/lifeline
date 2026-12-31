# LifeLine
Blood bank platform for donors, hospitals and blood bank staff.

**Features:** role-based dashboards, blood bag inventory with testing and expiry, ABO/Rh matching, urgent alerts, donation camps with map, certificates, analytics, QR codes.

**Stack:** Python, Django, Supabase PostgreSQL, Tailwind CSS, Chart.js, Leaflet, Vercel.

## Run locally
    python -m venv venv
    venv\Scripts\python.exe -m pip install -r requirements.txt
    venv\Scripts\python.exe manage.py migrate
    venv\Scripts\python.exe manage.py seed_demo
    venv\Scripts\python.exe manage.py runserver

Demo logins are on the login page. Set `DEMO=0` to turn them off. All demo data is made up.
