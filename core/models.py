from django.db import models
from django.urls import reverse
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    slug = models.SlugField(unique=True, verbose_name="URL-метка")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
        indexes = [models.Index(fields=['name']),]

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название тега", unique=True)
    slug = models.SlugField(max_length=100, unique=True, db_index=True, verbose_name="URL-метка")

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('tag', kwargs={'tag_slug': self.slug})


class AvailableManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)


class Dish(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='dishes')
    name = models.CharField(max_length=200, verbose_name="Название блюда")
    description = models.TextField(verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    image = models.ImageField(upload_to='dishes/', blank=True, verbose_name="Изображение")
    is_available = models.BooleanField(default=True, verbose_name="Доступно")
    slug = models.SlugField(max_length=100, unique=True, db_index=True, blank=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='dishes', verbose_name="Теги")
    objects = models.Manager()
    available = AvailableManager()

    def get_absolute_url(self):
        return reverse('dish_detail', kwargs={'dish_slug': self.slug})

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"

    def __str__(self):
        return self.name

    def discounted_price(self):
        """Возвращает цену блюда с учётом скидки (если есть)."""
        if hasattr(self, 'discount') and self.discount and self.discount.percent > 0:
            return self.price * (100 - self.discount.percent) / 100
        return self.price

class NutritionInfo(models.Model):
    dish = models.OneToOneField(Dish, on_delete=models.CASCADE, related_name='nutrition', verbose_name="Блюдо")
    calories = models.PositiveIntegerField(verbose_name="Калории (ккал)", default=0)
    proteins = models.DecimalField(max_digits=5, decimal_places=1, verbose_name="Белки (г)", default=0)
    fats = models.DecimalField(max_digits=5, decimal_places=1, verbose_name="Жиры (г)", default=0)
    carbs = models.DecimalField(max_digits=5, decimal_places=1, verbose_name="Углеводы (г)", default=0)

    class Meta:
        verbose_name = "Пищевая ценность"
        verbose_name_plural = "Пищевая ценность"

    def __str__(self):
        return f"Пищевая ценность для {self.dish.name}"


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_published=True)


class Review(models.Model):
    class Rating(models.IntegerChoices):
        ONE = 1, 'Очень плохо'
        TWO = 2, 'Плохо'
        THREE = 3, 'Нормально'
        FOUR = 4, 'Хорошо'
        FIVE = 5, 'Отлично'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews', verbose_name="Пользователь")
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(choices=Rating.choices, default=Rating.FIVE, verbose_name="Оценка")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")
    is_published = models.BooleanField(default=True, verbose_name="Опубликован")

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']

    def __str__(self):
        return f"Отзыв от {self.user.username}"

class Discount(models.Model):
    dish = models.OneToOneField(Dish, on_delete=models.CASCADE, related_name='discount')
    percent = models.PositiveIntegerField(default=0, verbose_name='Скидка %')
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Скидка"
        verbose_name_plural = "Скидки"

    def __str__(self):
        return f"{self.dish.name} - {self.percent}%"


# ========== КОРЗИНА И ЗАКАЗЫ ==========

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart', verbose_name="Пользователь")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создана")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлена")

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"

    def __str__(self):
        return f"Корзина {self.user.username}"

    def total_price(self):
        return sum(item.total_price() for item in self.items.all())

    def total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="Корзина")
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, verbose_name="Блюдо")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")

    class Meta:
        verbose_name = "Товар в корзине"
        verbose_name_plural = "Товары в корзине"
        unique_together = ('cart', 'dish')

    def __str__(self):
        return f"{self.dish.name} x {self.quantity}"

    def price(self):
        if hasattr(self.dish, 'discount') and self.dish.discount.percent > 0:
            return self.dish.price * (100 - self.dish.discount.percent) / 100
        return self.dish.price

    def total_price(self):
        return self.price() * self.quantity


class Order(models.Model):
    STATUS_CHOICES = (
        ('new', 'Новый'),
        ('processing', 'В обработке'),
        ('completed', 'Выполнен'),
        ('cancelled', 'Отменён'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders', verbose_name="Пользователь")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата заказа")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлён")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name="Статус")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Итого")
    delivery_address = models.TextField(blank=True, verbose_name="Адрес доставки")
    comment = models.TextField(blank=True, verbose_name="Комментарий к заказу")

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.id} от {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Заказ")
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, verbose_name="Блюдо")
    name = models.CharField(max_length=200, default='', blank=True, verbose_name="Название блюда на момент заказа")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу (со скидкой)")
    discount_percent = models.PositiveIntegerField(default=0, verbose_name="Скидка % на момент заказа")
    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.dish.name} x {self.quantity}"