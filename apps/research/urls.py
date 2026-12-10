from django.urls import path

from . import views

app_name = "research"
urlpatterns = [
    path("", views.index, name="index"),
    path("<str:slug>/", views.project_detail, name="project"),
]
