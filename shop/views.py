from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Product, Category, Brand, CarModel, Order, OrderItem

def home(request):
    categories = Category.objects.filter(parent=None)[:8]
    featured_products = Product.objects.filter(is_featured=True)[:8]
    latest_products = Product.objects.all().order_by('-created_at')[:8]
    brands = Brand.objects.all()[:10]
    
    return render(request, 'index.html', {
        'categories': categories,
        'featured_products': featured_products,
        'latest_products': latest_products,
        'brands': brands,
    })

def shop(request):
    products = Product.objects.all()
    
    # جستجو
    q = request.GET.get('q')
    if q:
        products = products.filter(
            Q(name__icontains=q) | 
            Q(oem_code__icontains=q) | 
            Q(brand__name__icontains=q)
        )
    
    # فیلترها
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
        
    brand_id = request.GET.get('brand')
    if brand_id:
        products = products.filter(brand_id=brand_id)
        
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price and max_price:
        products = products.filter(price__gte=min_price, price__lte=max_price)

    in_stock = request.GET.get('in_stock')
    if in_stock:
        products = products.filter(stock__gt=0)
        
    on_sale = request.GET.get('on_sale')
    if on_sale:
        products = products.filter(discount_price__isnull=False)

    return render(request, 'shop.html', {
        'products': products,
        'categories': Category.objects.all(),
        'brands': Brand.objects.all(),
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'product_detail.html', {'product': product})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    pid = str(product.id)
    
    if product.stock > cart.get(pid, {}).get('quantity', 0):
        if pid in cart:
            cart[pid]['quantity'] += 1
        else:
            cart[pid] = {'name': product.name, 'price': int(product.final_price), 'quantity': 1}
        request.session['cart'] = cart
        messages.success(request, f'{product.name} به سبد خرید اضافه شد.')
    else:
        messages.error(request, 'موجودی این محصول کافی نیست.')
        
    return redirect(request.META.get('HTTP_REFERER', 'shop'))

def cart_view(request):
    cart = request.session.get('cart', {})
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render(request, 'cart.html', {'cart': cart, 'total': total})

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
    return redirect('cart_view')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('home')
        
    if request.method == 'POST':
        total = sum(item['price'] * item['quantity'] for item in cart.values())
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            first_name=request.POST.get('fname'),
            last_name=request.POST.get('lname'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            total_price=total
        )
        for pid, item in cart.items():
            OrderItem.objects.create(
                order=order,
                product_id=pid,
                price=item['price'],
                quantity=item['quantity']
            )
        request.session['cart'] = {} 
        messages.success(request, f'سفارش شما با شماره {order.id} ثبت شد.')
        return redirect('home')

    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render(request, 'checkout.html', {'cart': cart, 'total': total})

def about(request): return render(request, 'about.html')
def contact(request): return render(request, 'contact.html')