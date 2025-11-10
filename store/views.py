from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from .models import Product, Cart
from django.http import JsonResponse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm

def home(request):
    products = Product.objects.all()  # Get all products from DB
    return render(request, 'store/home.html', {'products': products})


def product_detail(request, id):
    product = get_object_or_404(Product, pk=id)  # Get product by ID
    
    # Get up to 4 other products in the same category (exclude current product)
    related_products = Product.objects.filter(category=product.category).exclude(pk=id)[:4]
    
    return render(request, 'store/product_detail.html', {
        'product': product,
        'related_products': related_products  # Pass related products to template
    })


@login_required
def cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    
    cart_data = []
    total_price = 0
    for item in cart_items:
        subtotal = item.product.price * item.quantity
        total_price += subtotal
        cart_data.append({
            'item': item,
            'subtotal': subtotal
        })
    
    context = {
        'cart_data': cart_data,
        'total_price': total_price
    }
    return render(request, 'store/cart.html', context)


@login_required
def add_to_cart(request, id):
    # Get the product by ID
    product = get_object_or_404(Product, pk=id)
    
    # Get the quantity from the form, default is 1
    quantity = int(request.POST.get('quantity', 1))
    
    # Check if this product is already in the user's cart
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    
    if not created:
        # If product already exists in cart, increase the quantity
        cart_item.quantity += quantity
    else:
        # If new product in cart, set the quantity
        cart_item.quantity = quantity
    
    cart_item.save()  # Save to database
    
    # Redirect to cart page after adding
    return redirect('cart')


@login_required
def update_cart(request):
    if request.method == 'POST':
        cart_items = Cart.objects.filter(user=request.user)
        for item in cart_items:
            # Get updated quantity from the form
            qty = request.POST.get(f'quantity_{item.id}')
            # Check if remove checkbox is ticked
            remove = request.POST.get(f'remove_{item.id}')
            
            if remove:
                # Remove item from cart
                item.delete()
            elif qty:
                # Update quantity
                item.quantity = int(qty)
                item.save()
                
    return redirect('cart')
@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, 'store/checkout.html', context)
@login_required
def remove_cart_item(request, id):
    if request.method == 'POST':
        try:
            cart_item = Cart.objects.get(id=id, user=request.user)
            cart_item.delete()
            return JsonResponse({'success': True})
        except Cart.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'})
    return JsonResponse({'success': False, 'error': 'Invalid request'})
def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto login
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'store/register.html', {'form': form})
class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'Enter Username'})
        self.fields['password'].widget.attrs.update({'placeholder': 'Enter Password'})