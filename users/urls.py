from django.urls import path
from . import views

urlpatterns = [
    path('profile/me/', views.ProfileDetailView.as_view(), name='my-profile'),
]