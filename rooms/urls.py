from django.urls import path
from .views import RoomListCreateView

urlpatterns = [
    path('', RoomListCreateView.as_view(), name='rooms'),
]