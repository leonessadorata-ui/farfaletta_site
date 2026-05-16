from django.urls import path
from . import views
from django.contrib import admin

admin.site.site_header = "Панель управления FARFALETTA"
admin.site.index_title = "Управление контентом"

urlpatterns = [
    # Статические страницы
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('reviews-now/', views.reviews_now, name='reviews_now'),
    path('why/', views.why, name='why'),
    path('menu/', views.menu, name='menu'),
    path('dish/<slug:dish_slug>/', views.dish_detail, name='dish_detail'),
    path('tag/<slug:tag_slug>/', views.show_tag_dishes, name='tag'),
    path('category/<slug:slug>/', views.category, name='category'),

    # Управление блюдами (для директора)
    path('add-dish/', views.add_dish, name='add_dish'),
    path('delete-dish-list/', views.delete_dish_list, name='delete_dish_list'),
    path('delete-dish/<int:dish_id>/', views.delete_dish, name='delete_dish'),

    # Управление доступностью и скидками (админ/директор)
    path('manage-status/', views.manage_dishes_status, name='manage_dishes_status'),
    path('manage-discounts/', views.manage_discounts, name='manage_discounts'),

    # Корзина
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:dish_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<int:item_id>/', views.cart_update, name='cart_update'),

    # Заказы
    path('order/create/', views.create_order, name='order_create'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('my-orders/', views.my_orders, name='my_orders'),
]