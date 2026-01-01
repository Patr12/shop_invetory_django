# App ya usimamizi wa accounts (users, roles, permissions)
python manage.py startapp accounts  

# App ya inventory (bidhaa, stock, SKU, QR)
python manage.py startapp inventory  

# App ya orders (checkout, status: PENDING → DELIVERED → CONFIRMED)
python manage.py startapp orders  

# App ya reports (analytics, summaries)
python manage.py startapp reports

python3 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt

# 2) Create .env from template
cp backend/.env.example backend/.env

# 3) DB setup
createdb inventory

# 4) Migrate & superuser
python backend/manage.py migrate
python backend/manage.py createsuperuser

# 5) Run dev server
python backend/manage.py runserver

juma_inventory/
├─ backend/
│  ├─ manage.py
│  ├─ .env (local)
│  ├─ requirements.txt
│  ├─ juma_shop/               # project settings
│  │  ├─ __init__.py
│  │  ├─ settings.py
│  │  ├─ urls.py
│  │  ├─ wsgi.py
│  │  └─ asgi.py
│  ├─ accounts/
│  │  ├─ admin.py models.py views.py urls.py forms.py
│  ├─ catalog/
│  │  ├─ admin.py models.py views.py urls.py signals.py
│  ├─ inventory/
│  │  ├─ admin.py models.py views.py urls.py
│  ├─ orders/
│  │  ├─ admin.py models.py views.py urls.py services.py
│  ├─ delivery/
│  │  ├─ admin.py models.py views.py urls.py
│  ├─ reports/
│  │  ├─ views.py urls.py services.py
│  ├─ templates/
│  │  ├─ base.html
│  │  ├─ catalog/product_list.html
│  │  ├─ catalog/product_detail.html
│  │  ├─ orders/cart.html
│  │  └─ orders/checkout.html
│  └─ static/
│     ├─ css/main.css
│     └─ js/app.js
└─ README.md
