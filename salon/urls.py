from django.urls import path

from .views import (
    CarListView,
    CarDetailView,
    DealerListView,
    DealerDetailView,
)


urlpatterns = [
    path("cars/", CarListView.as_view(), name="car-list"),
    path("cars/<int:car_id>/", CarDetailView.as_view(), name="car-detail"),

    path("dealers/", DealerListView.as_view(), name="dealer-list"),
    path("dealers/<int:dealer_id>/", DealerDetailView.as_view(), name="dealer-detail"),
]