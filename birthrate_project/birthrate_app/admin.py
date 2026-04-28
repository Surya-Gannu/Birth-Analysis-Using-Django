from django.contrib import admin
from .models import Country, BirthRateRecord

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'region', 'income_group']
    search_fields = ['name', 'region']
    list_filter = ['region', 'income_group']

@admin.register(BirthRateRecord)
class BirthRateRecordAdmin(admin.ModelAdmin):
    list_display = ['country', 'year', 'birth_rate', 'fertility_rate', 'gdp_per_capita']
    list_filter = ['year', 'country__region']
    search_fields = ['country__name']
    ordering = ['-year', 'country__name']
