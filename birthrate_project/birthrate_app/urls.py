from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('predict/', views.predict_view, name='predict'),
    path('records/', views.records_table, name='records'),
    path('api/predict/', views.api_predict, name='api_predict'),
    path('api/trend/', views.api_trend, name='api_trend'),
    path('api/regional/', views.api_regional, name='api_regional'),
    path('api/top-bottom/', views.api_top_bottom, name='api_top_bottom'),
    path('api/correlation/', views.api_correlation, name='api_correlation'),
]
