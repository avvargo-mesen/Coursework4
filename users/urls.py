from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from .views import RegisterView, UserLoginView, email_verification, UserListView, toggle_user_block


app_name = 'users'

urlpatterns = [

     path('register/', views.RegisterView.as_view(), name ='register'),
     path('login/', views.UserLoginView.as_view(), name='login'),
     path('logout/', LogoutView.as_view(), name='logout'),
     path('email-confirm/<str:token>/', email_verification, name='email-confirm'),
     path('password-reset/', PasswordResetView.as_view(template_name='password_reset_form.html', email_template_name='password_reset_email.html', success_url=reverse_lazy('users:password_reset_done')),name='password_reset'),
     path('password-reset/done/', PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
     path('password-reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html', success_url=reverse_lazy('users:password_reset_complete')), name='password_reset_confirm'),
     path('password-reset/complete/', PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
     path('list/', UserListView.as_view(), name='user_list'),
     path('block/<int:pk>/', toggle_user_block, name='toggle_user_block'),
     ]