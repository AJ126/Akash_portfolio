from django.contrib import admin
from django.urls import include, path

from home.views import home

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
    path("api/", include("portfolio.urls")),
]
