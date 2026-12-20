from django.contrib import admin, messages
from django.utils.html import format_html
from .models import Category, CarModel, Order, OrderItem, Product

admin.site.site_header = 'پنل مدیریت گلشن'
admin.site.site_title = 'مدیریت قطعات برق خودرو'
admin.site.index_title = 'داشبورد جامع فروشگاه گلشن'
admin.site.index_template = 'admin/dashboard.html'


class LowStockFilter(admin.SimpleListFilter):
    title = 'وضعیت موجودی و کمبود کالا'
    parameter_name = 'stock_state'

    def lookups(self, request, model_admin):
        return (
            ('low', 'کم‌موجود (هشدار موجودی)'),
            ('out', 'ناموجود (صفر)'),
            ('ok', 'موجودی کافی'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'low':
            return queryset.filter(stock__gt=0, stock__lte=5)
        if self.value() == 'out':
            return queryset.filter(stock=0)
        if self.value() == 'ok':
            return queryset.filter(stock__gt=5)
        return queryset


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'slug', 'product_count')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

    @admin.display(description='تعداد قطعات')
    def product_count(self, obj):
        return obj.products.count()


@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'slug', 'compatible_count')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'brand')

    @admin.display(description='تعداد قطعات سازگار')
    def compatible_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'category', 'brand', 'part_number',
        'price_display', 'stock_badge', 'is_featured', 'is_active'
    )
    list_filter = ('category', 'car_models', 'is_active', 'is_featured', LowStockFilter)
    search_fields = ('name', 'part_number', 'brand', 'short_description')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('car_models',)
    list_editable = ('is_featured', 'is_active')
    actions = ['mark_featured', 'mark_unfeatured', 'restock_ten']

    @admin.display(description='قیمت (تومان)')
    def price_display(self, obj):
        if obj.has_discount:
            return format_html(
                '<span style="font-weight:bold;color:#0f172a;">{}</span> '
                '<del style="color:#94a3b8;">{}</del>',
                f'{obj.final_price:,}', f'{obj.price:,}'
            )
        return format_html('<span style="font-weight:bold;color:#0f172a;">{}</span>', f'{obj.price:,}')

    @admin.display(description='وضعیت موجودی')
    def stock_badge(self, obj):
        if obj.stock == 0:
            return format_html(
                '<span style="background:#fee2e2;color:#b91c1c;padding:4px 10px;'
                'border-radius:999px;font-weight:bold;font-size:12px;">ناموجود (۰)</span>'
            )
        if obj.is_low_stock:
            return format_html(
                '<span style="background:#fef3c7;color:#b45309;padding:4px 10px;'
                'border-radius:999px;font-weight:bold;font-size:12px;">⚠ کم‌موجود ({} عدد)</span>',
                obj.stock
            )
        return format_html(
            '<span style="background:#dcfce7;color:#166534;padding:4px 10px;'
            'border-radius:999px;font-weight:bold;font-size:12px;">موجود ({} عدد)</span>',
            obj.stock
        )

    @admin.action(description='ویژه کردن محصولات انتخاب‌شده')
    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, 'محصولات انتخاب‌شده ویژه شدند.', messages.SUCCESS)

    @admin.action(description='حذف حالت ویژه')
    def mark_unfeatured(self, request, queryset):
        queryset.update(is_featured=False)
        self.message_user(request, 'حالت ویژه برداشته شد.', messages.INFO)

    @admin.action(description='افزایش موجودی به ۱۰ عدد')
    def restock_ten(self, request, queryset):
        queryset.update(stock=10)
        self.message_user(request, 'موجودی محصولات انتخاب‌شده به ۱۰ عدد افزایش یافت.', messages.SUCCESS)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'price', 'quantity', 'subtotal_display')

    @admin.display(description='جمع ردیف')
    def subtotal_display(self, obj):
        return f'{obj.subtotal:,} تومان' if obj.pk else '-'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'total_price_display', 'status_badge', 'is_paid', 'created_at')
    list_filter = ('status', 'is_paid', 'created_at')
    search_fields = ('full_name', 'phone', 'address')
    inlines = [OrderItemInline]
    actions = ['mark_paid', 'mark_shipped', 'mark_delivered']

    @admin.display(description='مبلغ کل')
    def total_price_display(self, obj):
        return f'{obj.total_price:,} تومان'

    @admin.display(description='وضعیت')
    def status_badge(self, obj):
        colors = {
            'pending': ('#fef3c7', '#92400e'),
            'processing': ('#dbeafe', '#1e40af'),
            'shipped': ('#e0e7ff', '#3730a3'),
            'delivered': ('#dcfce7', '#166534'),
            'cancelled': ('#fee2e2', '#991b1b'),
        }
        bg, fg = colors.get(obj.status, ('#f1f5f9', '#334155'))
        return format_html(
            '<span style="background:{};color:{};padding:4px 10px;border-radius:999px;font-weight:bold;font-size:12px;">{}</span>',
            bg, fg, obj.get_status_display()
        )

    @admin.action(description='علامت‌گذاری به عنوان پرداخت‌شده')
    def mark_paid(self, request, queryset):
        queryset.update(is_paid=True)
        self.message_user(request, 'سفارش‌های انتخاب‌شده پرداخت‌شده شدند.', messages.SUCCESS)

    @admin.action(description='تغییر وضعیت به ارسال‌شده')
    def mark_shipped(self, request, queryset):
        queryset.update(status='shipped')
        self.message_user(request, 'وضعیت به ارسال‌شده تغییر کرد.', messages.INFO)

    @admin.action(description='تغییر وضعیت به تحویل‌شده')
    def mark_delivered(self, request, queryset):
        queryset.update(status='delivered', is_paid=True)
        self.message_user(request, 'سفارش‌ها تحویل‌شده ثبت شدند.', messages.SUCCESS)