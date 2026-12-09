from django.urls import path

from .views import (
    home_page,
)

urlpatterns = [
    path("demo/", home_page, name="schema_demo"),
]
