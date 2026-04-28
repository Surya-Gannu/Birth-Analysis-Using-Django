"""
Seed the database with realistic birth rate data.
Usage: python manage.py seed_data
"""
import random
from django.core.management.base import BaseCommand
from birthrate_app.models import Country, BirthRateRecord

COUNTRIES = [
    # (name, region, income_group, base_birth_rate_2000, trend_per_year, base_gdp_2000, base_fertility)
    ("Nigeria", "Sub-Saharan Africa", "Low Income", 43.2, -0.15, 800, 6.4),
    ("Niger", "Sub-Saharan Africa", "Low Income", 51.0, -0.12, 400, 7.6),
    ("Mali", "Sub-Saharan Africa", "Low Income", 48.5, -0.14, 350, 7.1),
    ("Chad", "Sub-Saharan Africa", "Low Income", 47.8, -0.13, 300, 6.9),
    ("Angola", "Sub-Saharan Africa", "Lower Middle Income", 44.1, -0.18, 600, 6.2),
    ("Ethiopia", "Sub-Saharan Africa", "Low Income", 40.5, -0.22, 280, 5.8),
    ("Kenya", "Sub-Saharan Africa", "Lower Middle Income", 34.2, -0.25, 950, 4.9),
    ("South Africa", "Sub-Saharan Africa", "Upper Middle Income", 22.5, -0.18, 3200, 2.9),
    ("Egypt", "Middle East & North Africa", "Lower Middle Income", 24.8, -0.20, 1600, 3.4),
    ("Morocco", "Middle East & North Africa", "Lower Middle Income", 20.1, -0.17, 1800, 2.7),
    ("Algeria", "Middle East & North Africa", "Lower Middle Income", 19.5, -0.12, 2000, 2.6),
    ("Saudi Arabia", "Middle East & North Africa", "High Income", 24.8, -0.25, 9500, 3.5),
    ("India", "South Asia", "Lower Middle Income", 26.1, -0.22, 720, 3.3),
    ("Pakistan", "South Asia", "Lower Middle Income", 33.5, -0.24, 680, 4.8),
    ("Bangladesh", "South Asia", "Lower Middle Income", 26.8, -0.28, 480, 3.5),
    ("Afghanistan", "South Asia", "Low Income", 47.2, -0.20, 180, 6.8),
    ("China", "East Asia & Pacific", "Upper Middle Income", 13.8, -0.05, 3000, 1.7),
    ("Japan", "East Asia & Pacific", "High Income", 9.5, -0.08, 38000, 1.4),
    ("South Korea", "East Asia & Pacific", "High Income", 13.4, -0.18, 17000, 1.5),
    ("Indonesia", "East Asia & Pacific", "Lower Middle Income", 21.5, -0.20, 900, 2.7),
    ("Philippines", "East Asia & Pacific", "Lower Middle Income", 26.8, -0.22, 1200, 3.5),
    ("Vietnam", "East Asia & Pacific", "Lower Middle Income", 19.8, -0.15, 700, 2.1),
    ("Thailand", "East Asia & Pacific", "Upper Middle Income", 14.2, -0.12, 2800, 1.7),
    ("Brazil", "Latin America & Caribbean", "Upper Middle Income", 20.2, -0.18, 4200, 2.4),
    ("Mexico", "Latin America & Caribbean", "Upper Middle Income", 22.8, -0.20, 6500, 2.8),
    ("Colombia", "Latin America & Caribbean", "Upper Middle Income", 21.5, -0.22, 3800, 2.6),
    ("Argentina", "Latin America & Caribbean", "Upper Middle Income", 18.8, -0.15, 7500, 2.4),
    ("Peru", "Latin America & Caribbean", "Upper Middle Income", 23.1, -0.20, 3200, 3.0),
    ("Bolivia", "Latin America & Caribbean", "Lower Middle Income", 28.5, -0.25, 1800, 3.8),
    ("United States", "North America", "High Income", 14.4, -0.08, 36000, 2.0),
    ("Canada", "North America", "High Income", 10.7, -0.04, 28000, 1.6),
    ("Germany", "Europe & Central Asia", "High Income", 8.8, 0.02, 25000, 1.4),
    ("France", "Europe & Central Asia", "High Income", 13.1, -0.05, 23000, 1.9),
    ("United Kingdom", "Europe & Central Asia", "High Income", 11.5, -0.04, 26000, 1.7),
    ("Italy", "Europe & Central Asia", "High Income", 9.3, -0.06, 22000, 1.3),
    ("Spain", "Europe & Central Asia", "High Income", 9.9, -0.08, 19000, 1.2),
    ("Poland", "Europe & Central Asia", "High Income", 9.8, -0.05, 8000, 1.4),
    ("Russia", "Europe & Central Asia", "Upper Middle Income", 8.7, 0.10, 5500, 1.2),
    ("Turkey", "Europe & Central Asia", "Upper Middle Income", 19.8, -0.22, 5200, 2.5),
    ("Ukraine", "Europe & Central Asia", "Lower Middle Income", 7.8, -0.05, 3200, 1.1),
    ("Sweden", "Europe & Central Asia", "High Income", 10.4, -0.02, 32000, 1.5),
    ("Norway", "Europe & Central Asia", "High Income", 13.2, -0.05, 42000, 1.8),
    ("Australia", "East Asia & Pacific", "High Income", 12.8, -0.06, 30000, 1.7),
    ("New Zealand", "East Asia & Pacific", "High Income", 14.0, -0.08, 22000, 2.0),
]


class Command(BaseCommand):
    help = 'Seed the database with birth rate data (2000–2023)'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')
        BirthRateRecord.objects.all().delete()
        Country.objects.all().delete()

        years = range(2000, 2024)
        created = 0

        for name, region, income, base_rate, trend, base_gdp, base_fertility in COUNTRIES:
            country = Country.objects.create(
                name=name, region=region, income_group=income
            )

            for i, year in enumerate(years):
                noise = random.uniform(-0.4, 0.4)
                birth_rate = round(max(6.0, base_rate + trend * i + noise), 1)
                fertility = round(max(1.0, base_fertility + (trend * 0.3) * i + random.uniform(-0.1, 0.1)), 2)
                gdp = round(base_gdp * (1.035 ** i) * random.uniform(0.97, 1.03), 0)
                infant_mort = round(max(2.0, (birth_rate * 0.8) - (i * 0.3) + random.uniform(-0.5, 0.5)), 1)
                life_exp = round(min(85, 55 + (100 / birth_rate) * 5 + random.uniform(-1, 1)), 1)
                urban = round(min(98, 30 + (income == "High Income") * 40 + i * 0.5 + random.uniform(-1, 1)), 1)

                BirthRateRecord.objects.create(
                    country=country,
                    year=year,
                    birth_rate=birth_rate,
                    fertility_rate=fertility,
                    infant_mortality=infant_mort,
                    life_expectancy=life_exp,
                    gdp_per_capita=gdp,
                    urbanization_rate=urban,
                )
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done. Created {Country.objects.count()} countries, {created} records.'
        ))
