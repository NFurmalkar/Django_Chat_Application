from django.contrib import admin
from django.urls import path,include
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('',views.login_view, name="login"),
    path('signup/',views.signup, name="signup"),
    path('verification_link/<uidb64>/<token>/',views.verification_link, name="verification_link"),
    path('logout/',views.logout_view, name="logout"),
    path('dashboard/',login_required(views.dashboard), name="dashboard"),
    path('user_profile/',login_required(views.userProfile), name="user_profile"),
    path('user_update_profile/<int:id>/',login_required(views.userUpdateProfile), name="user_update_profile"),
    path('forget_password/',views.forgetPassword, name="forget_password"),
    path('verification_rest_password_link/<uidb64>/<token>/', views.verification_link, name="verification_link"),
    path('rest_password_link/<uidb64>/<token>/', views.restPasswordLink, name="rest_password_link"),

]