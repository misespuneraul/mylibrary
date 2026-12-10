from django.urls import path
from accounts.views import MeView, UserListView

urlpatterns = [
    path("me/", MeView.as_view()),
    path("users/", UserListView.as_view()),
]