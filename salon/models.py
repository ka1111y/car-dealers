from django.db import models


class Dealer(models.Model):
    name = models.CharField(max_length=200, unique=True)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=255, blank=True)
    area = models.CharField(max_length=100, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.city})"


class Car(models.Model):
    firm = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()
    power = models.IntegerField()
    color = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    dealer = models.ForeignKey(
        Dealer,
        on_delete=models.CASCADE,
        related_name="cars",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["firm", "model"]

    def __str__(self):
        return f"{self.firm} {self.model} ({self.year})"