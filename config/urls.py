from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from depreciation.views import DepreciationUploadPageView


def health_check(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("", DepreciationUploadPageView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("api/depreciation/", include("depreciation.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    path("health/", health_check, name="health_check"),
]
