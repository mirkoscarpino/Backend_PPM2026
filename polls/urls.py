from django.urls import path
from . import views

urlpatterns = [
    path('polls/', views.PollListCreate.as_view(), name='poll-list'),

    path('polls/<int:pk>/', views.PollDetailView.as_view(), name='poll-detail'),

    path('polls/<int:pk>/results/', views.PollResultsView.as_view(), name='poll-results'),

    path('polls/<int:poll_id>/choices/', views.ChoiceCreateView.as_view(), name='choice-create'),

    path('polls/<int:poll_id>/choices/<int:choice_id>/vote/', views.VoteView.as_view(), name='vote'),
]