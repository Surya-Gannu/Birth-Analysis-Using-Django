import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .models import Country, BirthRateRecord
from . import analytics


def dashboard(request):
    summary = analytics.get_global_summary()
    countries = Country.objects.all().order_by('name')
    years = BirthRateRecord.objects.values_list('year', flat=True).distinct().order_by('year')

    default_countries = Country.objects.all()[:5]
    trend_data = analytics.get_trend_data(country_ids=[c.id for c in default_countries])
    regional = analytics.get_regional_comparison()
    top, bottom = analytics.get_top_bottom_countries()
    decade = analytics.get_decade_comparison()

    context = {
        'summary': summary,
        'countries': countries,
        'years': list(years),
        'trend_data': json.dumps(trend_data),
        'regional_data': json.dumps(regional),
        'top_countries': top,
        'bottom_countries': bottom,
        'decade_data': json.dumps(decade),
        'correlation_data': json.dumps(analytics.get_correlation_data()),
    }
    return render(request, 'birthrate_app/dashboard.html', context)


def predict_view(request):
    """Prediction page - GET shows form, POST returns prediction."""
    countries = Country.objects.all().order_by('name')
    result = None
    error = None

    if request.method == 'POST':
        country_name = request.POST.get('country', '').strip()
        year_str = request.POST.get('year', '').strip()

        if not country_name:
            error = 'Please select a country.'
        elif not year_str or not year_str.isdigit():
            error = 'Please enter a valid year.'
        else:
            target_year = int(year_str)
            if target_year < 1950 or target_year > 2100:
                error = 'Year must be between 1950 and 2100.'
            else:
                result = analytics.predict_birth_rate(country_name, target_year)
                if 'error' in result:
                    error = result['error']
                    result = None

    context = {
        'countries': countries,
        'result': result,
        'error': error,
        'post_country': request.POST.get('country', ''),
        'post_year': request.POST.get('year', ''),
    }
    return render(request, 'birthrate_app/predict.html', context)


@require_GET
def api_predict(request):
    country = request.GET.get('country', '')
    year = request.GET.get('year', '')
    if not country or not year:
        return JsonResponse({'error': 'country and year are required.'}, status=400)
    try:
        result = analytics.predict_birth_rate(country, int(year))
        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_GET
def api_trend(request):
    country_ids = request.GET.getlist('countries')
    start = request.GET.get('start')
    end = request.GET.get('end')
    data = analytics.get_trend_data(
        country_ids=country_ids or None,
        start_year=int(start) if start else None,
        end_year=int(end) if end else None,
    )
    return JsonResponse(data)


@require_GET
def api_regional(request):
    year = request.GET.get('year')
    data = analytics.get_regional_comparison(year=int(year) if year else None)
    return JsonResponse(data)


@require_GET
def api_top_bottom(request):
    year = request.GET.get('year')
    top, bottom = analytics.get_top_bottom_countries(year=int(year) if year else None)
    return JsonResponse({'top': top, 'bottom': bottom})


@require_GET
def api_correlation(request):
    data = analytics.get_correlation_data()
    return JsonResponse({'points': data})


def records_table(request):
    country_filter = request.GET.get('country', '')
    year_filter = request.GET.get('year', '')

    qs = BirthRateRecord.objects.select_related('country').order_by('-year', 'country__name')
    if country_filter:
        qs = qs.filter(country__name__icontains=country_filter)
    if year_filter:
        qs = qs.filter(year=year_filter)

    countries = Country.objects.all().order_by('name')
    years = BirthRateRecord.objects.values_list('year', flat=True).distinct().order_by('-year')

    context = {
        'records': qs[:200],
        'countries': countries,
        'years': list(years),
        'country_filter': country_filter,
        'year_filter': year_filter,
    }
    return render(request, 'birthrate_app/records.html', context)
