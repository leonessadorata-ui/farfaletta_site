import uuid
import os
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Dish, Review, Category, Tag, Discount, Cart, CartItem, Order, OrderItem
from .forms import DishModelForm, UploadFileForm, AddToCartForm, OrderCreateForm
from django.contrib import messages

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def handle_uploaded_file(f):
    ext = os.path.splitext(f.name)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    path = f"uploads/{unique_name}"
    with open(path, 'wb+') as destination:
        for chunk in f.chunks():
            destination.write(chunk)
    return path


def upload_file(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file_path = handle_uploaded_file(request.FILES['file'])
            return render(request, 'core/upload_success.html', {'file_path': file_path})
    else:
        form = UploadFileForm()
    return render(request, 'core/upload_form.html', {'form': form})


# ========== СТАТИЧЕСКИЕ СТРАНИЦЫ ==========
def index(request):
    return render(request, 'core/index.html')


def about(request):
    return render(request, 'core/about.html')


def contacts(request):
    return render(request, 'core/contacts.html')


def why(request):
    return render(request, 'core/why.html')


def menu(request):
    categories = Category.objects.filter(dishes__is_available=True).distinct()
    tags = Tag.objects.all()
    return render(request, 'core/menu.html', {
        'categories': categories,
        'tags': tags,
        'cat_selected': 0,
    })


def dish_detail(request, dish_slug):
    dish = get_object_or_404(Dish, slug=dish_slug, is_available=True)
    return render(request, 'core/dish_detail.html', {'dish': dish})


def reviews_now(request):
    reviews = Review.published.all().order_by('-created_at')
    return render(request, 'core/reviews_now.html', {'reviews': reviews})


def category(request, slug):
    category = get_object_or_404(Category, slug=slug)
    dishes = Dish.objects.filter(category=category, is_available=True).select_related('category')
    categories = Category.objects.filter(dishes__is_available=True).distinct()
    return render(request, 'core/menu.html', {
        'dishes': dishes,
        'categories': categories,
        'current_category': category,
    })


def show_tag_dishes(request, tag_slug):
    tag = get_object_or_404(Tag, slug=tag_slug)
    dishes = tag.dishes.filter(is_available=True).select_related('category')
    return render(request, 'core/dishes_by_tag.html', {'tag': tag, 'dishes': dishes, 'cat_selected': 0})


# ========== ПРОВЕРКИ ПРАВ ==========
def is_admin_or_director(user):
    return user.is_authenticated and (user.role in ['admin', 'director'] or user.is_superuser)


def is_director(user):
    return user.is_authenticated and (user.role == 'director' or user.is_superuser)


# ========== ДОБАВЛЕНИЕ БЛЮДА (только директор) ==========
@user_passes_test(is_director)
def add_dish(request):
    if request.method == 'POST':
        form = DishModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('menu')
    else:
        form = DishModelForm()
    return render(request, 'core/add_dish.html', {'form': form})


# ========== УПРАВЛЕНИЕ ДОСТУПНОСТЬЮ (админ/директор) ==========
@user_passes_test(is_admin_or_director)
def manage_dishes_status(request):
    dishes = Dish.objects.all()
    if request.method == 'POST':
        dish_id = request.POST.get('dish_id')
        is_available = request.POST.get('is_available') == 'on'
        dish = get_object_or_404(Dish, id=dish_id)
        dish.is_available = is_available
        dish.save()
        return redirect('manage_dishes_status')
    return render(request, 'core/manage_dishes_status.html', {'dishes': dishes})


# ========== УПРАВЛЕНИЕ СКИДКАМИ (админ/директор) ==========
@user_passes_test(is_admin_or_director)
def manage_discounts(request):
    dishes = Dish.objects.all()
    if request.method == 'POST':
        dish_id = request.POST.get('dish_id')
        percent = int(request.POST.get('percent', 0))
        dish = get_object_or_404(Dish, id=dish_id)
        discount, created = Discount.objects.get_or_create(dish=dish)
        discount.percent = percent
        if percent <= 0:
            discount.delete()
        else:
            discount.save()
        return redirect('manage_discounts')
    return render(request, 'core/manage_discounts.html', {'dishes': dishes})


# ========== УДАЛЕНИЕ БЛЮДА (только директор) ==========
@user_passes_test(is_director)
def delete_dish_list(request):
    dishes = Dish.objects.all()
    return render(request, 'core/delete_dish_list.html', {'dishes': dishes})


@user_passes_test(is_director)
def delete_dish(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    dish.delete()
    return redirect('delete_dish_list')


# ========== КОРЗИНА ==========
@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'core/cart_detail.html', {'cart': cart})


@login_required
def cart_add(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id, is_available=True)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, dish=dish)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f'Количество "{dish.name}" увеличено до {cart_item.quantity}')
    else:
        messages.success(request, f'Блюдо "{dish.name}" добавлено в корзину')
    # Возвращаемся на страницу, с которой пришли
    return redirect(request.META.get('HTTP_REFERER', 'menu'))


@login_required
def cart_remove(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('cart_detail')


@login_required
def cart_update(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity <= 0:
            cart_item.delete()
        else:
            cart_item.quantity = quantity
            cart_item.save()
    return redirect('cart_detail')


@login_required
def create_order(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    if not cart.items.exists():
        return redirect('cart_detail')
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = cart.total_price()
            order.save()
            for item in cart.items.all():
                # цена со скидкой
                price_with_discount = item.price()
                # процент скидки для этого блюда (0 если нет)
                discount_percent = item.dish.discount.percent if hasattr(item.dish, 'discount') and item.dish.discount else 0
                OrderItem.objects.create(
                    order=order,
                    dish=item.dish,
                    name=item.dish.name,
                    quantity=item.quantity,
                    price=price_with_discount,
                    discount_percent=discount_percent
                )
            cart.items.all().delete()
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderCreateForm()
    return render(request, 'core/create_order.html', {'cart': cart, 'form': form})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'core/order_detail.html', {'order': order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/my_orders.html', {'orders': orders})


# ========== ТЕСТОВАЯ ФОРМА И 404 ==========
def test_form(request):
    if request.method == 'POST':
        print("=== POST данные ===")
        print(request.POST)
    elif request.method == 'GET' and request.GET:
        print("=== GET данные ===")
        print(request.GET)
    return render(request, 'core/test_form.html')


def custom_404(request, exception):
    return render(request, '404.html', status=404)
@user_passes_test(is_director)
def edit_dish(request, dish_slug):
    dish = get_object_or_404(Dish, slug=dish_slug)
    if request.method == 'POST':
        form = DishModelForm(request.POST, request.FILES, instance=dish)
        if form.is_valid():
            form.save()
            return redirect('dish_detail', dish_slug=dish.slug)
    else:
        form = DishModelForm(instance=dish)
    return render(request, 'core/edit_dish.html', {'form': form, 'dish': dish})
