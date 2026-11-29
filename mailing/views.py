from django.shortcuts import render, get_object_or_404, redirect
from .models import Mailing, Client, Message, Attempt
from .forms import ClientForm, MessageForm, MailingForm
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.core.cache import cache

# Create your views here.

def home(request):
    total_mailings = cache.get('total_mailings')
    if total_mailings is None:
        total_mailings = Mailing.objects.count()
        cache.set('total_mailings', total_mailings, 60)
    active_mailings = cache.get('active_mailings')
    if active_mailings is None:
        active_mailings = Mailing.objects.filter(status='started').count()
        cache.set('active_mailings', active_mailings, 60)
    unique_clients = cache.get('unique_clients')
    if unique_clients is None:
        unique_clients = Client.objects.count()
        cache.set('unique_clients', unique_clients, 60)

    context = {
        'total_mailings': total_mailings,
        'active_mailings': active_mailings,
        'unique_clients': unique_clients,
        }
    return render(request, 'mailing/home.html', context)

# Клиенты

class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'mailing/client_list.html'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('mailing.can_view_all_clients'):
            return Client.objects.all()
        else:
            return Client.objects.filter(owner=self.request.user)

class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    template_name = 'mailing/client_form.html'
    form_class = ClientForm
    success_url = reverse_lazy('mailing:ClientList')

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        return super().form_valid(form)

class ClientUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Client
    template_name = 'mailing/client_form.html'
    form_class = ClientForm
    success_url = reverse_lazy('mailing:ClientList')

    def test_func(self):
        return self.get_object().owner == self.request.user


class ClientDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Client
    template_name = 'mailing/client_confirm_delete.html'
    success_url = reverse_lazy('mailing:ClientList')

    def test_func(self):
        return self.get_object().owner == self.request.user

#Сообщения

class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'mailing/message_list.html'

    def get_queryset(self):
        return Message.objects.filter(owner=self.request.user)



class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    template_name = 'mailing/message_form.html'
    form_class = MessageForm
    success_url = reverse_lazy('mailing:MessageList')

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        return super().form_valid(form)

class MessageUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Message
    template_name = 'mailing/message_form.html'
    form_class = MessageForm
    success_url = reverse_lazy('mailing:MessageList')

    def test_func(self):
        return self.get_object().owner == self.request.user


class MessageDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Message
    template_name = 'mailing/message_confirm_delete.html'
    success_url = reverse_lazy('mailing:MessageList')

    def test_func(self):
        return self.get_object().owner == self.request.user

#Рассылка

class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailing_list.html'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('mailing.can_view_all_mailings'):
            return Mailing.objects.all()
        else:
            return Mailing.objects.filter(owner=self.request.user)

class MailingCreateView(LoginRequiredMixin, CreateView):
    model = Mailing
    template_name = 'mailing/mailing_form.html'
    form_class = MailingForm
    success_url = reverse_lazy('mailing:MailingList')

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        return super().form_valid(form)

class MailingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Mailing
    template_name = 'mailing/mailing_form.html'
    form_class = MailingForm
    success_url = reverse_lazy('mailing:MailingList')

    def test_func(self):
        return self.get_object().owner == self.request.user


class MailingDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:MailingList')

    def test_func(self):
        return self.get_object().owner == self.request.user

class MailingDetailView(LoginRequiredMixin, DetailView):
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj

@login_required
def send_mailing(request, pk):

    mailing = get_object_or_404(Mailing, pk=pk)
    now = timezone.now()
    attempts = []
    if mailing.start_time <= now <= mailing.end_time:
        mailing.update_status()
        for recipient in mailing.recipients.all():
            try:
                send_mail(mailing.message.subject, mailing.message.body, settings.DEFAULT_FROM_EMAIL,[recipient.email])
                attempts.append(Attempt(attempt_time=timezone.now(), status='success', server_response='Письмо успешно отправлено', mailing=mailing))
            except:
                attempts.append(Attempt(attempt_time=timezone.now(), status='failed', server_response='Письмо не отправлено', mailing=mailing))
        Attempt.objects.bulk_create(attempts)
        messages.success(request, 'Рассылка успешно выполнена')
    else:
        messages.error(request, 'Время рассылки ещё не наступило или уже истекло')
    return redirect('mailing:MailingDetail', pk=pk)

@login_required
def disable_mailing(request, pk):
    if not request.user.has_perm('mailing.can_disable_mailing'):
        return redirect('mailing:MailingList')
    else:
        mailing = get_object_or_404(Mailing, pk=pk)
        mailing.status = 'finished'
        mailing.save(update_fields=['status'])
        messages.success(request, 'Рассылка отключена')
        return redirect('mailing:MailingList')




