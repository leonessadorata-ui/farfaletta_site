import re
from django import forms
from .models import Category, Dish
from django.core.validators import MinLengthValidator, MaxLengthValidator, MinValueValidator, MaxValueValidator

# Класс AddDishForm (не используется, оставлен для истории)
class AddDishForm(forms.Form):
    name = forms.CharField(
        max_length=200, label='Название блюда',
        validators=[MinLengthValidator(3, message='Минимум 3 символа')],
        help_text='Например: «Маргарита»'
    )
    slug = forms.SlugField(
        max_length=100, label='URL-метка (slug)',
        validators=[MinLengthValidator(5, message='Минимум 5 символов'),
                    MaxLengthValidator(100, message='Максимум 100 символов')],
        help_text='Только латиница, дефисы, цифры'
    )
    description = forms.CharField(widget=forms.Textarea, required=False, label='Описание')
    price = forms.DecimalField(
        max_digits=10, decimal_places=2, label='Цена (руб)',
        validators=[MinValueValidator(0, message='Цена не может быть отрицательной'),
                    MaxValueValidator(10000, message='Максимальная цена 10000 руб.')],
    )
    category = forms.ModelChoiceField(queryset=Category.objects.all(), label='Категория', empty_label='Выберите категорию')
    image = forms.ImageField(required=False, label='Изображение')
    is_available = forms.BooleanField(required=False, initial=True, label='Доступно')

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and not re.match(r'^[А-Яа-яЁё\s\-]+$', name):
            raise forms.ValidationError('Название должно содержать только русские буквы, пробелы и дефис.')
        return name

    def clean_slug(self):
        slug = self.cleaned_data.get('slug')
        if slug and Dish.objects.filter(slug=slug).exists():
            raise forms.ValidationError('Такой slug уже существует. Придумайте другой.')
        return slug


class DishModelForm(forms.ModelForm):
    class Meta:
        model = Dish
        fields = ['name', 'slug', 'description', 'price', 'category', 'image', 'is_available']
        labels = {
            'name': 'Название блюда',
            'slug': 'URL-метка (slug)',
            'description': 'Описание',
            'price': 'Цена (руб)',
            'category': 'Категория',
            'image': 'Изображение',
            'is_available': 'Доступно',
        }
        help_texts = {'slug': 'Только латиница, дефисы, цифры'}
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите название'}),
            'slug': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'tomatnaya-picca'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-file'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }

    # Валидация названия (только русские буквы, пробел, дефис)
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and not re.match(r'^[А-Яа-яЁё\s\-]+$', name):
            raise forms.ValidationError('Название должно содержать только русские буквы, пробелы и дефис.')
        return name

    # Валидация slug (уникальность, кроме текущего объекта)
    def clean_slug(self):
        slug = self.cleaned_data.get('slug')
        if not slug:
            return slug
        qs = Dish.objects.filter(slug=slug)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Такой slug уже существует. Придумайте другой.')
        return slug

    # Валидация цены (дополнительная проверка, хотя есть MinValueValidator)
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError('Цена не может быть отрицательной.')
        return price


class UploadFileForm(forms.Form):
    file = forms.FileField(label='Выберите файл')
from django import forms
from .models import Order

class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=99, initial=1, label='Количество')

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['delivery_address', 'comment']
        widgets = {
            'delivery_address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Укажите адрес доставки'}),
            'comment': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Особые пожелания'}),
        }

# Формы для корзины и заказов
from django import forms

class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=99, initial=1, label='Количество')

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order  # импорт Order надо добавить в начале forms.py
        fields = ['delivery_address', 'comment']
        widgets = {
            'delivery_address': forms.Textarea(attrs={'rows': 3}),
            'comment': forms.Textarea(attrs={'rows': 2, 'required': False}),
        }