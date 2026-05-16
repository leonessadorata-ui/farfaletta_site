from django.contrib import admin
from core import views
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include


handler404 = 'core.views.custom_404'
admin.site.site_header = "Панель управления FARFALETTA"
admin.site.index_title = "Управление контентом ресторана"
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('why/', views.why, name='why'),
    path('reviews-now/', views.reviews_now, name='reviews_now'),
    path('category/<slug:slug>/', views.category, name='category'),
    path('menu/', views.menu, name='menu'),
    path('add_dish/', views.add_dish, name='add_dish'),
    path('dish/<slug:dish_slug>/', views.dish_detail, name='dish_detail'),
    path('tag/<slug:tag_slug>/', views.show_tag_dishes, name='tag'),
    path('test-form/', views.test_form, name='test_form'),
    path('upload/', views.upload_file, name='upload_file'),
    path('users/', include('users.urls', namespace='users')),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:dish_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<int:item_id>/', views.cart_update, name='cart_update'),
    path('order/create/', views.create_order, name='order_create'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('my-orders/', views.my_orders, name='my_orders'),
    # Управление доступностью и скидками (админ/директор)
    path('manage-status/', views.manage_dishes_status, name='manage_dishes_status'),
    path('manage-discounts/', views.manage_discounts, name='manage_discounts'),

    # Удаление блюд (только директор)
    path('delete-dish-list/', views.delete_dish_list, name='delete_dish_list'),
    path('delete-dish/<int:dish_id>/', views.delete_dish, name='delete_dish'),
    path('edit-dish/<slug:dish_slug>/', views.edit_dish, name='edit_dish'),

    path('chat/', include('chat.urls')),
]
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
