from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, ContactForm
from .models import CarModel, Category, Order, OrderItem, Product


def _get_cart(request):
    return request.session.setdefault('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def home(request):
    featured_products = Product.objects.filter(is_active=True, is_featured=True).prefetch_related('car_models')[:8]
    if not featured_products:
        featured_products = Product.objects.filter(is_active=True).prefetch_related('car_models')[:8]

    latest_products = Product.objects.filter(is_active=True).select_related('category').prefetch_related('car_models')[:8]
    categories = Category.objects.all()[:8]
    car_models = CarModel.objects.all()
    low_stock_deals = Product.objects.filter(is_active=True, stock__gt=0).order_by('stock')[:4]

    return render(request, 'home.html', {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
        'car_models': car_models,
        'low_stock_deals': low_stock_deals,
    })


def index(request):
    return render(request, 'index.html', {
        'featured_products': Product.objects.filter(is_active=True)[:6],
        'categories': Category.objects.all()[:6],
        'car_models': CarModel.objects.all()[:8],
    })


def shop(request):
    return product_list(request, template_name='shop.html')


def product_list(request, template_name='product_list.html'):
    products = Product.objects.filter(is_active=True).select_related('category').prefetch_related('car_models')

    category_slug = request.GET.get('category')
    car_slug = request.GET.get('car')
    q = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'newest')
    stock_filter = request.GET.get('stock')

    selected_category = None
    selected_car = None

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    if car_slug:
        selected_car = get_object_or_404(CarModel, slug=car_slug)
        products = products.filter(car_models=selected_car)

    if stock_filter == 'in':
        products = products.filter(stock__gt=0)

    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(part_number__icontains=q) |
            Q(brand__icontains=q) |
            Q(short_description__icontains=q) |
            Q(description__icontains=q) |
            Q(car_models__name__icontains=q)
        ).distinct()

    if sort == 'cheap':
        products = products.order_by('price')
    elif sort == 'expensive':
        products = products.order_by('-price')
    else:
        products = products.order_by('-is_featured', '-created_at')

    context = {
        'products': products,
        'categories': Category.objects.all(),
        'car_models': CarModel.objects.all(),
        'selected_category': selected_category,
        'selected_car': selected_car,
        'query': q,
        'sort': sort,
        'stock_filter': stock_filter,
    }
    return render(request, template_name, context)


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_active=True).prefetch_related('car_models')
    return render(request, 'product_list.html', {
        'products': products,
        'categories': Category.objects.all(),
        'car_models': CarModel.objects.all(),
        'selected_category': category,
        'selected_car': None,
        'query': '',
        'sort': 'newest',
        'stock_filter': '',
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category').prefetch_related('car_models'),
        slug=slug,
        is_active=True
    )
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id).prefetch_related('car_models')[:4]

    return render(request, 'product_detail.html', {
        'product': product,
        'related_products': related_products,
    })


def cart_view(request):
    return render(request, 'cart.html')


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1) or 1)
    if quantity < 1:
        quantity = 1

    cart = _get_cart(request)
    key = str(product.id)

    if product.stock <= 0:
        messages.warning(request, f'«{product.name}» فعلاً ناموجود است.')
        return redirect(request.POST.get('next') or 'shop:shop')

    new_qty = cart.get(key, 0) + quantity
    if new_qty > product.stock:
        new_qty = product.stock
        messages.warning(request, f'حداکثر موجودی «{product.name}» {product.stock} عدد است.')

    cart[key] = new_qty
    _save_cart(request, cart)
    messages.success(request, f'«{product.name}» به سبد خرید اضافه شد.')
    return redirect(request.POST.get('next') or 'shop:cart')


@require_POST
def update_cart(request, product_id):
    cart = _get_cart(request)
    key = str(product_id)
    action = request.POST.get('action')

    if key in cart:
        if action == 'remove':
            del cart[key]
            messages.info(request, 'قطعه از سبد خرید حذف شد.')
        elif action == 'increase':
            cart[key] = int(cart[key]) + 1
        elif action == 'decrease':
            if int(cart[key]) > 1:
                cart[key] = int(cart[key]) - 1
            else:
                del cart[key]
        elif 'quantity' in request.POST:
            qty = int(request.POST.get('quantity', 1) or 0)
            if qty > 0:
                cart[key] = qty
            else:
                del cart[key]

    _save_cart(request, cart)
    return redirect('shop:cart')


def checkout(request):
    cart = _get_cart(request)
    if not cart:
        messages.warning(request, 'سبد خرید شما خالی است.')
        return redirect('shop:shop')

    product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
    products = {str(p.id): p for p in Product.objects.filter(id__in=product_ids, is_active=True)}

    items = []
    total_price = 0
    for pid_str, qty in cart.items():
        product = products.get(str(pid_str))
        if not product:
            continue
        qty_int = int(qty)
        subtotal = product.final_price * qty_int
        total_price += subtotal
        items.append({'product': product, 'quantity': qty_int, 'subtotal': subtotal})

    if not items:
        messages.warning(request, 'محصولات سبد خرید دیگر موجود نیستند.')
        return redirect('shop:cart')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total_price = total_price
            order.save()

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    product_name=item['product'].name,
                    price=item['product'].final_price,
                    quantity=item['quantity'],
                )
                item['product'].stock = max(0, item['product'].stock - item['quantity'])
                item['product'].save(update_fields=['stock'])

            _save_cart(request, {})
            return redirect('shop:order_success', order_id=order.id)
    else:
        form = CheckoutForm()

    return render(request, 'checkout.html', {
        'form': form,
        'items': items,
        'total_price': total_price,
    })


def order_success(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items'), id=order_id)
    return render(request, 'order_success.html', {'order': order})


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, 'پیام شما ثبت شد. کارشناسان فنی گلشن به‌زودی تماس می‌گیرند.')
            return redirect('shop:contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


def why_venex(request):
    return render(request, 'why-venex.html')