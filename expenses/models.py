
from django.db import models


class Expense(models.Model):
    user = models.ForeignKey(
    'auth.User',
    on_delete=models.CASCADE,
    null=True,
    blank=True
)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    category = models.CharField(max_length=50)

    description = models.TextField(blank=True)

    date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} - ₹{self.amount}"
    


class Income(models.Model):
    user = models.ForeignKey(
    'auth.User',
    on_delete=models.CASCADE,
    null=True,
    blank=True
)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    source = models.CharField(max_length=50)

    description = models.TextField(blank=True)

    date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source} - ₹{self.amount}"

class Budget(models.Model):
    user = models.ForeignKey(
    'auth.User',
    on_delete=models.CASCADE,
    null=True,
    blank=True
)
    month = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Budget - {self.month.strftime('%B %Y')} - ₹{self.amount}"