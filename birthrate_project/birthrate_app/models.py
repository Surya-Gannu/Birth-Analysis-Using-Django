from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    region = models.CharField(max_length=100)
    income_group = models.CharField(max_length=50)

    class Meta:
        verbose_name_plural = "countries"
        ordering = ['name']

    def __str__(self):
        return self.name


class BirthRateRecord(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='birth_rates')
    year = models.IntegerField()
    birth_rate = models.FloatField(help_text="Births per 1,000 population")
    fertility_rate = models.FloatField(null=True, blank=True, help_text="Children per woman")
    infant_mortality = models.FloatField(null=True, blank=True, help_text="Deaths per 1,000 live births")
    life_expectancy = models.FloatField(null=True, blank=True)
    gdp_per_capita = models.FloatField(null=True, blank=True)
    urbanization_rate = models.FloatField(null=True, blank=True, help_text="% urban population")

    class Meta:
        ordering = ['country', 'year']
        unique_together = ['country', 'year']

    def __str__(self):
        return f"{self.country.name} ({self.year}): {self.birth_rate}"
