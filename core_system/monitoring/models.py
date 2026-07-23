from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.name

class Beneficiary(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    enrollment_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class KPI(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    metric_name = models.CharField(max_length=200) # e.g., "Students Placed"
    target_value = models.IntegerField()
    current_value = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.metric_name} - {self.project.name}"