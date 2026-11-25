from .models import Restaurant, Category, FoodItem, Order, OrderItem
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required

from .models import Restaurant, Category, FoodItem


# Homepage
def home(request):
    restaurants = Restaurant.objects.all()
    categories = Category.objects.all()
    food_items = FoodItem.objects.all()

    context = {
        'restaurants': restaurants,
        'categories': categories,
        'food_items': food_items,
    }

    return render(request, 'restaurants/index.html', context)


# Restaurant details
def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    food_items = restaurant.food_items.all()

    context = {
        'restaurant': restaurant,
        'food_items': food_items,
    }

    return render(request, 'restaurants/restaurant_detail.html', context)


# User Registration
def signup_view(request):

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, 'restaurants/signup.html', {'form': form})


# User Login
def login_view(request):

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'restaurants/login.html', {'form': form})


# User Logout
def logout_view(request):

    if request.method == 'POST':
        logout(request)

    return redirect('home')
# Add item to cart
def add_to_cart(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(FoodItem, id=item_id)

        cart = request.session.get('cart', {})

        quantity = int(request.POST.get('quantity', 1))
        quantity = max(1, min(quantity, 20))

        item_id = str(item_id)

        if item_id in cart:
            cart[item_id] += quantity
        else:
            cart[item_id] = quantity

        request.session['cart'] = cart

    return redirect('cart')

# View cart
def cart_view(request):
    cart = request.session.get('cart', {})

    cart_items = []
    total = 0

    for item_id, quantity in cart.items():
        try:
            item = FoodItem.objects.get(id=item_id)

            subtotal = item.price * quantity

            cart_items.append({
                'item': item,
                'quantity': quantity,
                'subtotal': subtotal
            })

            total += subtotal

        except FoodItem.DoesNotExist:
            continue

    context = {
        'cart_items': cart_items,
        'total': total,
        'item_count': sum(entry['quantity'] for entry in cart_items),
    }

    return render(request, 'restaurants/cart.html', context)


# Update item quantity
def update_cart(request, item_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        item_id = str(item_id)

        if item_id in cart:
            action = request.POST.get('action')

            if action == 'increase':
                cart[item_id] = min(cart[item_id] + 1, 20)

            elif action == 'decrease':
                cart[item_id] -= 1

                if cart[item_id] <= 0:
                    cart.pop(item_id)

            request.session['cart'] = cart

    return redirect('cart')


# Remove item from cart
def remove_from_cart(request, item_id):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        cart.pop(str(item_id), None)
        request.session['cart'] = cart

    return redirect('cart')
def food_detail(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id)
    return render(request, 'restaurants/food_detail.html', {'item': item})
# checkout
@login_required(login_url='login')
def checkout(request):


    cart = request.session.get('cart', {})

    if not cart:
        return redirect('cart')

    cart_items = []
    subtotal = 0

    for item_id, quantity in cart.items():

        try:
            item = FoodItem.objects.get(id=item_id)

            item_total = item.price * quantity

            cart_items.append({
                'item': item,
                'quantity': quantity,
                'subtotal': item_total
            })

            subtotal += item_total

        except FoodItem.DoesNotExist:
            continue

    if not cart_items:
        return redirect('cart')

    delivery_fee = 30
    total = subtotal + delivery_fee

    if request.method == 'POST':

        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()

        if not customer_name or not phone or not address:
            return render(request, 'restaurants/checkout.html', {
                'cart_items': cart_items,
                'subtotal': subtotal,
                'delivery_fee': delivery_fee,
                'total': total,
                'error': 'Please fill in all customer details.'
            })

        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            phone=phone,
            address=address,
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            total_amount=total,
            payment_method='Cash on Delivery',
            payment_status='Pending',
            order_status='Confirmed',
            delivery_method='Home Delivery',
            estimated_delivery='30-45 minutes'
        )

        for entry in cart_items:
            OrderItem.objects.create(
                order=order,
                food_name=entry['item'].name,
                price=entry['item'].price,
                quantity=entry['quantity'],
                subtotal=entry['subtotal']
            )

        request.session['cart'] = {}

        return redirect('order_success', order_id=order.id)

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': total,
    }

    return render(request, 'restaurants/checkout.html', context)

# Order Confirmation
def order_success(request, order_id):

    order = get_object_or_404(Order, id=order_id)

    return render(request, 'restaurants/order_success.html', {
        'order': order
    })
# Customer Profile
@login_required(login_url='login')
def profile_view(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    context = {
        'user': request.user,
        'orders': orders,
    }

    return render(request, 'restaurants/profile.html', context)