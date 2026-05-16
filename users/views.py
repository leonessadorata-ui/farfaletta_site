from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordChangeView, PasswordChangeDoneView
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, UpdateView, DetailView   # добавили DetailView
from django.contrib.auth import get_user_model
from .forms import RegisterUserForm, LoginUserForm, ProfileUserForm, UserPasswordChangeForm

User = get_user_model()

class RegisterUser(CreateView):
    form_class = RegisterUserForm
    template_name = 'users/register.html'
    extra_context = {'title': 'Регистрация'}
    success_url = reverse_lazy('users:login')

class LoginUser(LoginView):
    form_class = LoginUserForm
    template_name = 'users/login.html'
    extra_context = {'title': 'Авторизация'}
    def get_success_url(self):
        return reverse_lazy('home')

# ========== ПРОФИЛЬ: ПРОСМОТР ==========
class ProfileDetailView(LoginRequiredMixin, DetailView):
    """Отображение профиля (только чтение)."""
    model = User
    template_name = 'users/profile.html'
    context_object_name = 'profile_user'
    extra_context = {'title': 'Профиль'}

    def get_object(self, queryset=None):
        return self.request.user

# ========== ПРОФИЛЬ: РЕДАКТИРОВАНИЕ ==========
class ProfileEditView(LoginRequiredMixin, UpdateView):
    """Редактирование профиля."""
    model = User
    form_class = ProfileUserForm
    template_name = 'users/profile_edit.html'
    extra_context = {'title': 'Редактирование профиля'}

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse_lazy('users:profile')

# ========== СМЕНА ПАРОЛЯ ==========
class UserPasswordChange(PasswordChangeView):
    form_class = UserPasswordChangeForm
    template_name = 'users/password_change_form.html'
    success_url = reverse_lazy('users:password_change_done')
    extra_context = {'title': 'Смена пароля'}

class UserPasswordChangeDone(PasswordChangeDoneView):
    template_name = 'users/password_change_done.html'
    extra_context = {'title': 'Пароль изменён'}

# ========== ВОССТАНОВЛЕНИЕ ПАРОЛЯ ==========
class UserPasswordReset(PasswordResetView):
    template_name = 'users/password_reset_form.html'
    email_template_name = 'users/password_reset_email.html'
    success_url = reverse_lazy('users:password_reset_done')

class UserPasswordResetDone(PasswordResetDoneView):
    template_name = 'users/password_reset_done.html'

class UserPasswordResetConfirm(PasswordResetConfirmView):
    template_name = 'users/password_reset_confirm.html'
    success_url = reverse_lazy('users:password_reset_complete')

class UserPasswordResetComplete(PasswordResetCompleteView):
    template_name = 'users/password_reset_complete.html'