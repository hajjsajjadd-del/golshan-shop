from django.conf import settings
from django.db.models import F, Q, Sum
from django.utils import timezone

from .models import Category, Order, Product


def cart_summary(request):
    cart = request.session.get('cart', {})
    items = []
    total_quantity = 0
    total_price = 0

    if cart:
        product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
        products = Product.objects.filter(id__in=product_ids, is_active=True)
        product_map = {str(p.id): p for p in products}

        for pid_str, qty in cart.items():
            product = product_map.get(str(pid_str))
            if not product:
                continue
            qty_int = int(qty)
            subtotal = product.final_price * qty_int
            total_quantity += qty_int
            total_price += subtotal
            items.append({
                'product': product,
                'quantity': qty_int,
                'subtotal': subtotal,
            })

    try:
        categories = Category.objects.all()
    except Exception:
        categories = []

    return {
        'nav_categories': categories,
        'cart_items': items,
        'cart_total_quantity': total_quantity,
        'cart_total_price': total_price,
    }


def admin_dashboard_stats(request):
    if not request.path.startswith('/admin'):
        return {}

    if not getattr(request, 'user', None) or not request.user.is_staff:
        return {}

    threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)
    today = timezone.localdate()

    low_stock_qs = Product.objects.filter(stock__gt=0, stock__lte=F('low_stock_limit'))
    out_of_stock_qs = Product.objects.filter(stock=0)
    active_qs = Product.objects.filter(is_active=True)

    total_stock_units = Product.objects.aggregate(total=Sum('stock'))['total'] or 0
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    today_orders = Order.objects.filter(created_at__date=today).count()
    total_revenue = Order.objects.aggregate(total=Sum('total_price'))['total'] or 0
    paid_revenue = Order.objects.filter(is_paid=True).aggregate(total=Sum('total_price'))['total'] or 0

    low_stock_list = low_stock_qs.select_related('category').order_by('stock')[:10]
    recent_orders = Order.objects.order_by('-created_at')[:6]
    categories_breakdown = Category.objects.annotate(
        items_count=Sum('products__stock'),
        products_count=Sum('products__id')
    ).order_by('-products_count')

    return {
        'admin_dashboard': {
            'threshold': threshold,
            'total_products': Product.objects.count(),
            'active_products': active_qs.count(),
            'low_stock_count': low_stock_qs.count(),
            'out_of_stock_count': out_of_stock_qs.count(),
            'total_stock_units': total_stock_units,
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'today_orders': today_orders,
            'total_revenue': total_revenue,
            'paid_revenue': paid_revenue,
            'low_stock_list': low_stock_list,
            'out_of_stock_list': out_of_stock_qs.select_related('category')[:6],
            'recent_orders': recent_orders,
            'categories_breakdown': categories_breakdown,
        }
    }