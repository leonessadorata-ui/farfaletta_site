from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('client', 'Клиент'),
        ('admin', 'Администратор'),
        ('director', 'Директор'),
    )
    photo = models.ImageField(upload_to='users/%Y/%m/%d/', blank=True, null=True, verbose_name='Фото')
    date_birth = models.DateTimeField(blank=True, null=True, verbose_name='Дата рождения')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client', verbose_name='Роль')

    def __str__(self):
        return self.username

    # Вспомогательные методы для проверки прав
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser or self.role == 'director'

    def is_director(self):
        return self.role == 'director' or self.is_superuser