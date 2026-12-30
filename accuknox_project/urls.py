from django.urls import path

from signals_demo import views

urlpatterns = [
    path("", views.home),
    path("question1/", views.question1),
    path("question2/", views.question2),
    path("question3/", views.question3),
    path("rectangle/", views.rectangle),
]
