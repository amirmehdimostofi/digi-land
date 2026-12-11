from django.urls import path

from .views import set_language

app_name = "core"

urlpatterns = [
    path("setlang/", set_language, name="set_language"),
]
