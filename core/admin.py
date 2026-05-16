from django.contrib import admin
from django.utils.html import mark_safe
from .models import Category, Dish, Tag, Review
from django.contrib import messages
from .models import NutritionInfo

@admin.register(NutritionInfo)
class NutritionInfoAdmin(admin.ModelAdmin):
    list_display = ('dish', 'calories', 'proteins', 'fats', 'carbs')
    list_filter = ('dish__category',)
    search_fields = ('dish__name',)
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name', 'slug')
    search_fields = ('name',)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name', 'slug')
    search_fields = ('name',)

class PriceFilter(admin.SimpleListFilter):
    title = 'Цена'
    parameter_name = 'price_range'

    def lookups(self, request, model_admin):
        return (
            ('cheap', 'Дешёвые (< 300 ₽)'),
            ('medium', 'Средние (300–800 ₽)'),
            ('expensive', 'Дорогие (> 800 ₽)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'cheap':
            return queryset.filter(price__lt=300)
        if self.value() == 'medium':
            return queryset.filter(price__gte=300, price__lte=800)
        if self.value() == 'expensive':
            return queryset.filter(price__gt=800)
        return queryset

@admin.action(description='Опубликовать выбранные блюда')
def make_published(modeladmin, request, queryset):
    updated = queryset.update(is_available=True)
    modeladmin.message_user(request, f'Опубликовано {updated} блюд.', messages.SUCCESS)

@admin.action(description='Снять с публикации выбранные блюда')
def make_draft(modeladmin, request, queryset):
    updated = queryset.update(is_available=False)
    modeladmin.message_user(request, f'Снято с публикации {updated} блюд.', messages.WARNING)

@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ('name', 'dish_photo', 'category', 'price', 'is_available')
    list_display_links = ('name',)
    list_editable = ('is_available', 'price')
    search_fields = ('name', 'category__name')
    list_filter = ('category', 'is_available')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('tags',)
    fieldsets = (
        ('Основное', {
            'fields': ('name', 'slug', 'category', 'description', 'price', 'image')
        }),
        ('Доступность и теги', {
            'fields': ('is_available', 'tags')
        }),
    )

    @admin.display(description='Фото')
    def dish_photo(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="50" height="50" style="object-fit: cover;" />')
        return 'Нет фото'

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'rating', 'is_published', 'created_at')
    list_filter = ('rating', 'is_published', 'created_at')
    search_fields = ('user__username', 'text')
    list_editable = ('is_published',)