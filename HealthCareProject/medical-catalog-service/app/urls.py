from django.urls import path
from django.http import JsonResponse

def health_check(request):
    return JsonResponse({"status": "ok", "service": "medical-catalog-service"})

urlpatterns = [
    path('api/catalog/health', health_check),
]
