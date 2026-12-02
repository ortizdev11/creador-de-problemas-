from django.urls import path
from . import views

urlpatterns=[
    path("", views.enviadorProblemas, name="enviador-de-problemas")
]