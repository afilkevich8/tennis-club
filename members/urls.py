from django.urls import path
from . import views

urlpatterns = [
    path('members/', views.members_view, name='members'),
    path('member/<int:id>/', views.member_actions, name='member_action'),
    path('leagues/', views.leagues_view, name='leagues_view'),
    path('league/<int:id>/', views.league_view, name='league_view'),
]