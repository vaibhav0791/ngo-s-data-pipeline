from django.contrib import admin
from django.urls import path
from monitoring.views import add_beneficiary, dashboard, export_beneficiaries_csv # <-- Import it here

urlpatterns = [
    path('admin/', admin.site.urls),
    path('add-beneficiary/', add_beneficiary, name='add_beneficiary'),
    path('dashboard/', dashboard, name='dashboard'),
    path('export-csv/', export_beneficiaries_csv, name='export_csv'), # <-- Add this line
]