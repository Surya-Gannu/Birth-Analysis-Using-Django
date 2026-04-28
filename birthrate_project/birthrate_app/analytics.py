import json
import statistics
from collections import defaultdict
from .models import BirthRateRecord, Country


def predict_birth_rate(country_name: str, target_year: int):
    """
    Predict birth rate for a country in a future (or past) year using
    linear regression on historical data from the DB.
    Returns a dict with prediction, confidence, trend info, and context.
    """
    try:
        country = Country.objects.get(name__iexact=country_name)
    except Country.DoesNotExist:
        return {'error': f'Country "{country_name}" not found in database.'}

    records = list(
        BirthRateRecord.objects.filter(country=country)
        .order_by('year')
        .values('year', 'birth_rate', 'fertility_rate', 'life_expectancy', 'gdp_per_capita')
    )

    if len(records) < 3:
        return {'error': 'Not enough historical data to make a prediction.'}

    years  = [r['year'] for r in records]
    rates  = [r['birth_rate'] for r in records]
    n      = len(years)
    x_mean = statistics.mean(years)
    y_mean = statistics.mean(rates)

    # Least-squares linear regression
    numerator   = sum((years[i] - x_mean) * (rates[i] - y_mean) for i in range(n))
    denominator = sum((years[i] - x_mean) ** 2 for i in range(n))
    slope       = numerator / denominator if denominator else 0
    intercept   = y_mean - slope * x_mean

    predicted = round(intercept + slope * target_year, 2)
    predicted  = max(5.0, predicted)   # floor: no country below 5

    # R² for confidence
    ss_res = sum((rates[i] - (intercept + slope * years[i])) ** 2 for i in range(n))
    ss_tot = sum((rates[i] - y_mean) ** 2 for i in range(n))
    r2     = round(1 - ss_res / ss_tot, 3) if ss_tot else 1.0
    confidence = round(min(r2 * 100, 99), 1)

    # Trend description
    if slope < -0.5:
        trend_label = 'Rapidly Declining'
        trend_icon  = '↘'
    elif slope < -0.1:
        trend_label = 'Gradually Declining'
        trend_icon  = '↘'
    elif slope > 0.1:
        trend_label = 'Increasing'
        trend_icon  = '↗'
    else:
        trend_label = 'Stable'
        trend_icon  = '→'

    # Global benchmark for context
    latest_year = max(years)
    all_latest  = list(BirthRateRecord.objects.filter(year=latest_year).values_list('birth_rate', flat=True))
    global_avg  = round(statistics.mean(all_latest), 1) if all_latest else None

    # Category
    if predicted >= 35:
        category = 'Very High'
    elif predicted >= 20:
        category = 'High'
    elif predicted >= 12:
        category = 'Moderate'
    elif predicted >= 8:
        category = 'Low'
    else:
        category = 'Very Low'

    # Historical data for sparkline
    history = [{'year': r['year'], 'rate': r['birth_rate']} for r in records]

    latest_record = records[-1]

    return {
        'country':       country.name,
        'region':        country.region,
        'income_group':  country.income_group,
        'target_year':   target_year,
        'predicted_rate': predicted,
        'confidence':    confidence,
        'r2':            r2,
        'trend_label':   trend_label,
        'trend_icon':    trend_icon,
        'slope':         round(slope, 3),
        'category':      category,
        'global_avg':    global_avg,
        'latest_known':  {'year': latest_record['year'], 'rate': latest_record['birth_rate']},
        'history':       history,
        'data_points':   n,
    }


def get_global_summary():
    """Compute global birth rate statistics."""
    records = BirthRateRecord.objects.select_related('country')
    if not records.exists():
        return {}

    all_rates = list(records.values_list('birth_rate', flat=True))
    latest_year = records.order_by('-year').first().year

    latest = records.filter(year=latest_year)
    latest_rates = list(latest.values_list('birth_rate', flat=True))

    highest = latest.order_by('-birth_rate').select_related('country').first()
    lowest = latest.order_by('birth_rate').select_related('country').first()

    return {
        'total_records': records.count(),
        'total_countries': Country.objects.count(),
        'year_range': f"{records.order_by('year').first().year}–{latest_year}",
        'latest_year': latest_year,
        'global_avg': round(statistics.mean(latest_rates), 2),
        'global_median': round(statistics.median(latest_rates), 2),
        'highest_country': highest.country.name if highest else '—',
        'highest_rate': round(highest.birth_rate, 1) if highest else 0,
        'lowest_country': lowest.country.name if lowest else '—',
        'lowest_rate': round(lowest.birth_rate, 1) if lowest else 0,
    }


def get_trend_data(country_ids=None, start_year=None, end_year=None):
    """Return yearly trend data for charting."""
    qs = BirthRateRecord.objects.select_related('country')
    if country_ids:
        qs = qs.filter(country_id__in=country_ids)
    if start_year:
        qs = qs.filter(year__gte=start_year)
    if end_year:
        qs = qs.filter(year__lte=end_year)

    grouped = defaultdict(list)
    for r in qs.order_by('year'):
        grouped[r.country.name].append({'year': r.year, 'rate': r.birth_rate})

    return dict(grouped)


def get_regional_comparison(year=None):
    """Average birth rates by region for a given year."""
    qs = BirthRateRecord.objects.select_related('country')
    if year:
        qs = qs.filter(year=year)
    else:
        latest = qs.order_by('-year').first()
        if latest:
            qs = qs.filter(year=latest.year)

    regional = defaultdict(list)
    for r in qs:
        regional[r.country.region].append(r.birth_rate)

    result = {
        region: round(statistics.mean(rates), 2)
        for region, rates in regional.items()
        if rates
    }
    return dict(sorted(result.items(), key=lambda x: x[1], reverse=True))


def get_correlation_data():
    """Return GDP vs birth rate data for scatter plot."""
    records = BirthRateRecord.objects.select_related('country').filter(
        gdp_per_capita__isnull=False
    ).order_by('-year')

    seen = set()
    points = []
    for r in records:
        if r.country.name not in seen:
            seen.add(r.country.name)
            points.append({
                'country': r.country.name,
                'region': r.country.region,
                'gdp': round(r.gdp_per_capita, 0),
                'birth_rate': r.birth_rate,
                'year': r.year,
            })
    return points


def get_top_bottom_countries(year=None, n=5):
    """Get top N highest and lowest birth-rate countries."""
    qs = BirthRateRecord.objects.select_related('country')
    if year:
        qs = qs.filter(year=year)
    else:
        latest = qs.order_by('-year').first()
        if latest:
            qs = qs.filter(year=latest.year)

    top = list(qs.order_by('-birth_rate')[:n].values(
        'country__name', 'country__region', 'birth_rate', 'year'))
    bottom = list(qs.order_by('birth_rate')[:n].values(
        'country__name', 'country__region', 'birth_rate', 'year'))

    return top, bottom


def get_decade_comparison():
    """Compare average rates by decade."""
    records = BirthRateRecord.objects.all()
    decade_data = defaultdict(list)
    for r in records:
        decade = (r.year // 10) * 10
        decade_data[decade].append(r.birth_rate)

    return {
        f"{decade}s": round(statistics.mean(rates), 2)
        for decade, rates in sorted(decade_data.items())
        if rates
    }
