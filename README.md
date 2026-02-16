# Reservio - Rezervační systém kurtů

![Django](https://img.shields.io/badge/Django-5.x-green)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Tests](https://img.shields.io/badge/Tests-25%20passing-brightgreen)

**Profesionální white-label rezervační systém pro sportovní kurty** - padel, tenis, squash, badminton a další.

## Demo

🌐 **Live demo:** [bodichek.pythonanywhere.com](https://bodichek.pythonanywhere.com)

## Funkce

### Pro uživatele
- ✅ Registrace a přihlášení
- ✅ Týdenní přehled dostupnosti kurtů
- ✅ Rezervace s real-time kontrolou dostupnosti (AJAX)
- ✅ Správa vlastních rezervací (vytvoření, úprava, zrušení)
- ✅ Uživatelský profil s historií rezervací
- ✅ Countdown do další rezervace

### Pro administrátory
- ✅ Správa všech rezervací s paginací
- ✅ CRUD operace pro kurty
- ✅ Django Admin rozhraní

### Technické
- ✅ Responzivní design (Bootstrap 5)
- ✅ White-label ready (customizace brandingu)
- ✅ 25 automatizovaných testů
- ✅ Připraveno pro produkci (WhiteNoise, split settings)
- ✅ Česká lokalizace

## Technologie

| Kategorie | Technologie |
|-----------|-------------|
| Backend | Django 5.x, Python 3.10+ |
| Frontend | Bootstrap 5, Font Awesome |
| Databáze | SQLite (dev), PostgreSQL ready |
| Hosting | PythonAnywhere, Heroku, VPS |

## Instalace

```bash
# Klonování
git clone https://github.com/your-username/reservio.git
cd reservio

# Virtuální prostředí
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Závislosti
pip install -r requirements.txt

# Environment
export DJANGO_SECRET_KEY="your-secret-key"

# Databáze
python manage.py migrate
python manage.py createsuperuser

# Spuštění
python manage.py runserver
```

## White-Label Konfigurace

Nastavte environment proměnné pro customizaci brandingu:

```bash
export BRAND_NAME="Vaše Firma"
export BRAND_PRIMARY_COLOR="#007bff"
export BRAND_LOGO_URL="/static/logo.png"
export BRAND_EMAIL="info@example.com"
export BRAND_SPORT_TYPE="tenis"
```

Podporované sporty: `padel`, `tenis`, `squash`, `badminton`

## Struktura projektu

```
reservio/
├── config/                 # Django konfigurace
│   ├── settings/
│   │   ├── base.py        # Společná nastavení
│   │   ├── development.py # Lokální vývoj
│   │   └── production.py  # Produkce
│   └── urls.py
├── reservations/          # Hlavní aplikace
│   ├── models.py          # Court, Reservation
│   ├── views.py           # Business logika
│   ├── forms.py           # Formuláře
│   ├── branding.py        # White-label konfigurace
│   ├── constants.py       # Provozní konstanty
│   └── templates/
├── tests.py               # 25 testů
└── requirements.txt
```

## API Endpoints

| Endpoint | Metoda | Popis |
|----------|--------|-------|
| `/` | GET | Domovská stránka |
| `/weekly/` | GET | Týdenní přehled |
| `/make-reservation/` | GET/POST | Vytvoření rezervace |
| `/check-availability/` | GET | AJAX kontrola dostupnosti |
| `/profile/` | GET/POST | Uživatelský profil |
| `/admin-reservations/` | GET | Admin přehled |
| `/admin-courts/` | GET | Správa kurtů |

## Testy

```bash
python manage.py test reservations
```

**Pokrytí:** Modely, Views, Forms, API endpoints (25 testů)

## Roadmap

- [ ] Email notifikace (potvrzení, připomínky)
- [ ] Platební integrace (Stripe, GoPay)
- [ ] Opakující se rezervace
- [ ] Členské tarify a slevy
- [ ] REST API pro mobilní aplikace
- [ ] Multi-language support

## Licence

MIT License - volně použitelné pro komerční i nekomerční účely.

---

*Vytvořeno s ❤️ v České republice*
