from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.views.generic import ListView, DetailView
from django.urls import reverse_lazy, reverse
from django.contrib.auth import login
from django.core.mail import send_mail
from django.contrib.auth.views import LoginView
from django.conf import settings
import secrets
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required

from users.models import User
from .forms import UserRegisterForm, UserLoginForm

# Create your views here.

class RegisterView(CreateView):
    form_class = UserRegisterForm
    template_name = 'register.html'
    success_url = reverse_lazy('mailing:home')

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        user.token = secrets.token_hex(16)
        user.save()
        host = self.request.get_host()
        url = f"http://{host}/users/email-confirm/{user.token}/"
        send_mail('Подтверждение почты', f'Перейдите по ссылке для подтверждения регистрации: {url}', settings.DEFAULT_FROM_EMAIL, [user.email])
        return super().form_valid(form)

def email_verification(request, token):
    user = get_object_or_404(User, token=token)
    user.is_active = True
    user.token = None
    user.save()
    return redirect('users:login')

class UserLoginView(LoginView):
    form_class = UserLoginForm
    template_name = 'login.html'

class UserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = User
    template_name = 'user_list.html'
    permission_required = 'users.can_view_all_users'

@login_required
def toggle_user_block(request, pk):
    if not request.user.has_perm('users.can_block_user'):
        return redirect('users:user_list')
    user = get_object_or_404(User, pk=pk)
    if user != request.user:
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
    return redirect('users:user_list')
