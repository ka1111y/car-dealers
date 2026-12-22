
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from salon.ui_views import car_ui


urlpatterns = [
    path("", car_ui, name="car-ui"),

    path("admin/", admin.site.urls),

    path("api/", include("salon.urls")),
    path("api/", include("library.urls")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
