from django.contrib import admin
from .models import Project, Beneficiary, KPI

admin.site.register(Project)
admin.site.register(Beneficiary)
admin.site.register(KPI)