from django.contrib import admin
from django.urls import path,include
from . import views

urlpatterns = [
    path('friendlist/',views.friendList, name="friendlist"),
    path('chat/', views.chat, name="chat"),
    path('chat/<int:id>/',views.chat, name="chat"),

]