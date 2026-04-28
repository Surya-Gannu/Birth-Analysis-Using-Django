# Birth Rate Analysis — Django Project

A minimalist data science web application for analyzing global birth rates
across 44 countries from 2000–2023.

## Features
- Interactive trend charts (multi-country, date-filtered)
- Regional average comparison by year
- GDP per capita vs birth rate scatter plot
- Decade-over-decade average analysis
- Highest/lowest birth rate rankings
- Filterable data records table
- REST-style JSON API endpoints

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Seed the database with sample data
python manage.py seed_data

# 5. (Optional) Create a superuser for Django admin
python manage.py createsuperuser

# 6. Run the development server
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

## API Endpoints

| Endpoint | Params | Description |
|---|---|---|
| `/api/trend/` | `countries`, `start`, `end` | Time-series birth rate data |
| `/api/regional/` | `year` | Average rate per world region |
| `/api/top-bottom/` | `year` | Top 5 highest and lowest |
| `/api/correlation/` | — | GDP vs birth rate data points |

## Project Structure

```
birthrate_project/
├── birthrate_project/        # Django config
│   ├── settings.py
│   └── urls.py
├── birthrate_app/
│   ├── models.py             # Country, BirthRateRecord
│   ├── views.py              # Page + API views
│   ├── analytics.py          # Data analysis functions
│   ├── admin.py
│   ├── management/commands/
│   │   └── seed_data.py      # Data seeder
│   └── templates/
│       └── birthrate_app/
│           ├── base.html
│           ├── dashboard.html
│           └── records.html
├── manage.py
└── requirements.txt
```
