from django.urls import path
from .consumers import SignalConsumer

websocket_urlpatterns = [
    path("ws/", SignalConsumer.as_asgi()),
]