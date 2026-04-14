from django.contrib import admin
from django.urls import path
from interfaces.views import PatientProfileAPIView, PatientInsuranceAPIView, PatientAddressAPIView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/patients', PatientProfileAPIView.as_view(), name='patient-profile-create'),
    path('api/patients/<str:user_id>', PatientProfileAPIView.as_view(), name='patient-profile-get'),
    path('api/patients/<str:user_id>/insurance', PatientInsuranceAPIView.as_view(), name='patient-insurance-add'),
    path('api/patients/<str:user_id>/address', PatientAddressAPIView.as_view(), name='patient-address-add'),
]
