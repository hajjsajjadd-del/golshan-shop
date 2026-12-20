categories_breakdown = Category.objects.annotate(
    items_count=Sum('products__stock'),
    products_count=Count('products', distinct=True)
).order_by('-products_count')