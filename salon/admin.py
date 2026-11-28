from django.contrib import admin

from .models import Car, Dealer


@admin.register(Dealer)
class DealerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "city", "area", "rating")
    search_fields = ("name", "city")
    list_filter = ("city", "area")


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("id", "firm", "model", "year", "power", "color", "price", "dealer")
    search_fields = ("firm", "model")
    list_filter = ("firm", "year", "color", "dealer")