from urllib.parse import quote

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField('نام دسته‌بندی', max_length=120)
    slug = models.SlugField('اسلاگ', max_length=140, unique=True, blank=True)
    description = models.TextField('توضیحات', blank=True)
    icon = models.CharField('آیکون', max_length=50, blank=True, default='⚡')

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('shop:category_detail', kwargs={'slug': self.slug})


class CarModel(models.Model):
    name = models.CharField('نام خودرو', max_length=120)
    slug = models.SlugField('اسلاگ', max_length=140, unique=True, blank=True)
    brand = models.CharField('شرکت سازنده', max_length=100, default='ایران‌خودرو / سایپا')

    class Meta:
        verbose_name = 'مدل خودرو'
        verbose_name_plural = 'مدل‌های خودرو'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.brand})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='دسته‌بندی'
    )
    car_models = models.ManyToManyField(
        CarModel,
        related_name='products',
        blank=True,
        verbose_name='خودروهای سازگار'
    )
    name = models.CharField('نام قطعه', max_length=200)
    slug = models.SlugField('اسلاگ', max_length=220, unique=True, blank=True)
    part_number = models.CharField('کد فنی قطعه', max_length=100, blank=True)
    brand = models.CharField('برند سازنده', max_length=100, default='اصلی')
    price = models.PositiveIntegerField('قیمت (تومان)')
    discount_price = models.PositiveIntegerField('قیمت با تخفیف (تومان)', null=True, blank=True)
    stock = models.PositiveIntegerField('موجودی انبار', default=10)
    low_stock_limit = models.PositiveIntegerField(
        'حد هشدار کمبود موجودی',
        default=getattr(settings, 'LOW_STOCK_THRESHOLD', 5)
    )
    short_description = models.CharField('توضیح کوتاه', max_length=255, blank=True)
    description = models.TextField('توضیحات کامل', blank=True)
    image = models.ImageField('تصویر', upload_to='products/', blank=True, null=True)
    image_url = models.URLField('لینک تصویر خارجی', blank=True)
    is_active = models.BooleanField('فعال', default=True)
    is_featured = models.BooleanField('ویژه', default=False)
    created_at = models.DateTimeField('تاریخ ایجاد', auto_now_add=True)
    updated_at = models.DateTimeField('آخرین بروزرسانی', auto_now=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('shop:product_detail', kwargs={'slug': self.slug})

    @property
    def final_price(self):
        if self.discount_price and self.discount_price < self.price:
            return self.discount_price
        return self.price

    @property
    def has_discount(self):
        return bool(self.discount_price and self.discount_price < self.price)

    @property
    def discount_percent(self):
        if self.has_discount and self.price > 0:
            return int(((self.price - self.discount_price) / self.price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock <= self.low_stock_limit

    @property
    def stock_status_label(self):
        if self.stock == 0:
            return 'ناموجود'
        if self.is_low_stock:
            return f'تنها {self.stock} عدد باقی‌مانده'
        return f'موجود در انبار ({self.stock} عدد)'

    @property
    def display_image(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        title = quote(self.name[:24])
        sub = quote(self.category.name[:20] if self.category_id else 'قطعه برقی')
        svg = (
            "data:image/svg+xml;utf8,"
            "<svg xmlns='http://www.w3.org/2000/svg' width='600' height='420' viewBox='0 0 600 420'>"
            "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
            "<stop offset='0%' stop-color='%230f172a'/><stop offset='100%' stop-color='%231e3a8a'/>"
            "</linearGradient></defs>"
            "<rect width='600' height='420' fill='url(%23g)'/>"
            "<circle cx='520' cy='70' r='120' fill='%23ffffff' fill-opacity='0.06'/>"
            "<circle cx='80' cy='360' r='140' fill='%233b82f6' fill-opacity='0.15'/>"
            "<rect x='190' y='95' width='220' height='150' rx='24' fill='%23ffffff' fill-opacity='0.12' stroke='%2393c5fd' stroke-width='3'/>"
            "<text x='300' y='155' text-anchor='middle' fill='%23ffffff' font-size='42' font-family='Tahoma'>⚡</text>"
            "<text x='300' y='200' text-anchor='middle' fill='%23dbeafe' font-size='18' font-family='Tahoma'>" + sub + "</text>"
            "<text x='300' y='300' text-anchor='middle' fill='%23ffffff' font-size='22' font-weight='bold' font-family='Tahoma'>" + title + "</text>"
            "<text x='300' y='338' text-anchor='middle' fill='%2393c5fd' font-size='15' font-family='Tahoma'>قطعات برق خودرو گلشن</text>"
            "</svg>"
        )
        return svg


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('processing', 'در حال پردازش'),
        ('shipped', 'ارسال شده'),
        ('delivered', 'تحویل شده'),
        ('cancelled', 'لغو شده'),
    ]

    full_name = models.CharField('نام و نام خانوادگی', max_length=150)
    phone = models.CharField('شماره تماس', max_length=20)
    address = models.TextField('آدرس کامل')
    postal_code = models.CharField('کد پستی', max_length=20, blank=True)
    note = models.CharField('یادداشت', max_length=255, blank=True)
    total_price = models.PositiveIntegerField('مبلغ کل (تومان)')
    status = models.CharField('وضعیت سفارش', max_length=20, choices=STATUS_CHOICES, default='pending')
    is_paid = models.BooleanField('پرداخت شده', default=False)
    created_at = models.DateTimeField('تاریخ ثبت', auto_now_add=True)

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f"سفارش #{self.id} - {self.full_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='سفارش')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, verbose_name='محصول')
    product_name = models.CharField('نام محصول', max_length=200)
    price = models.PositiveIntegerField('قیمت واحد (تومان)')
    quantity = models.PositiveIntegerField('تعداد', default=1)

    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity