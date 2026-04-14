from django.urls import path
from django.http import JsonResponse

def health_check(request):
    return JsonResponse({"status": "ok", "service": "recommender-ai-service"})

def recommend_view(request):
    return JsonResponse({"user_id": request.GET.get('user_id'), "recommendations": []})

urlpatterns = [
    path('api/recommend/health', health_check),
    path('api/recommend', recommend_view),
]
