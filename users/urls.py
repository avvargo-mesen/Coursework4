from django.urls import path
from . import views
from django.contrib.auth.views import LoginView, LogoutView
from .views import RegisterView, UserLoginView, email_verification


app_name = 'users'

urlpatterns = [

     path('register/', views.RegisterView.as_view(), name ='register'),
     path('login/', views.UserLoginView.as_view(), name='login'),
     path('logout/', LogoutView.as_view(), name='logout'),
     path('email-confirm/<str:token>/', email_verification, name='email-confirm')
     ]