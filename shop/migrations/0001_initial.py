from django.db import migrations, models
import django.db.models.deletion


def seed_initial_data(apps, schema_editor):
    Category = apps.get_model('shop', 'Category')
    CarModel = apps.get_model('shop', 'CarModel')
    Product = apps.get_model('shop', 'Product')

    cat_relay, _ = Category.objects.get_or_create(
        slug='relay-fuse',
        defaults={'name': 'رله و فیوز', 'icon': '⚡', 'description': 'رله‌های دوبل، فیوزهای اصلی و مینیاتوری خودرو'}
    )
    cat_wiring, _ = Category.objects.get_or_create(
        slug='wiring',
        defaults={'name': 'دسته سیم و وایر', 'icon': '🔌', 'description': 'دسته سیم موتور، وایر شمع و کابل‌های برقی'}
    )
    cat_sensor, _ = Category.objects.get_or_create(
        slug='sensor-coil',
        defaults={'name': 'سنسور و کوئل', 'icon': '🛰️', 'description': 'سنسور اکسیژن، دور موتور، دریچه گاز و کوئل'}
    )
    cat_power, _ = Category.objects.get_or_create(
        slug='alternator-starter',
        defaults={'name': 'دینام و استارت', 'icon': '🔋', 'description': 'دینام، استارت، ذغال دینام و اتوماتیک'}
    )
    cat_lighting, _ = Category.objects.get_or_create(
        slug='lighting',
        defaults={'name': 'لامپ و چراغ', 'icon': '💡', 'description': 'لامپ جلو، مه‌شکن، لامپ عقب و فلاشر'}
    )

    pride, _ = CarModel.objects.get_or_create(slug='pride', defaults={'name': 'پراید ۱۳۱ / ۱۱۱', 'brand': 'سایپا'})
    samand, _ = CarModel.objects.get_or_create(slug='samand', defaults={'name': 'سمند EF7 / LX', 'brand': 'ایران‌خودرو'})
    p206, _ = CarModel.objects.get_or_create(slug='peugeot-206', defaults={'name': 'پژو ۲۰۶ تیپ ۲ تا ۵', 'brand': 'ایران‌خودرو'})
    p405, _ = CarModel.objects.get_or_create(slug='peugeot-405', defaults={'name': 'پژو ۴۰۵ / پارس', 'brand': 'ایران‌خودرو'})
    tiba, _ = CarModel.objects.get_or_create(slug='tiba', defaults={'name': 'تیبا / ساینا', 'brand': 'سایپا'})
    shahin, _ = CarModel.objects.get_or_create(slug='shahin', defaults={'name': 'شاهین', 'brand': 'سایپا'})

    products_data = [
        {
            'name': 'رله دوبل برقی پراید و تیبا',
            'slug': 'relay-double-pride',
            'category': cat_relay,
            'part_number': 'GL-RL-101',
            'brand': 'کروز / اصلی',
            'price': 480000,
            'discount_price': 420000,
            'stock': 3,
            'low_stock_limit': 5,
            'short_description': 'رله دوبل اصلی مخصوص سیستم برق‌رسانی پراید، تیبا و ساینا',
            'description': 'رله دوبل یکی از قطعات کلیدی برق خودرو است که وظیفه تأمین برق پمپ بنزین و انژکتورها را بر عهده دارد. این قطعه با کیفیت بالا و تست‌شده عرضه می‌شود و از خرابی زودرس جلوگیری می‌کند.',
            'is_featured': True,
            'cars': [pride, tiba],
        },
        {
            'name': 'کوئل دوبل چهار گوشه پژو ۲۰۶ و سمند',
            'slug': 'coil-pack-206-samand',
            'category': cat_sensor,
            'part_number': 'GL-CL-204',
            'brand': 'بوش / اصلی',
            'price': 1650000,
            'discount_price': 1490000,
            'stock': 2,
            'low_stock_limit': 5,
            'short_description': 'کوئل دوبل فابریک سازگار با موتور TU5 و EF7',
            'description': 'کوئل دوبل وظیفه جرقه‌زنی دقیق در موتورهای انژکتوری را دارد. کاهش مصرف سوخت، شتاب‌گیری روان و جلوگیری از ریپ زدن موتور از مزایای این قطعه اصل است.',
            'is_featured': True,
            'cars': [p206, samand],
        },
        {
            'name': 'دسته سیم موتور کامل پراید کاربرات و انژکتور',
            'slug': 'wiring-harness-pride',
            'category': cat_wiring,
            'part_number': 'GL-WH-310',
            'brand': 'ایران‌سیم',
            'price': 2900000,
            'discount_price': None,
            'stock': 4,
            'low_stock_limit': 5,
            'short_description': 'دسته سیم اصلی با سوکت‌های استاندارد و عایق مقاوم',
            'description': 'دسته سیم کامل موتور پراید با روکش مقاوم در برابر حرارت و روغن و سوکت‌های استاندارد فابریک.',
            'is_featured': True,
            'cars': [pride],
        },
        {
            'name': 'سنسور اکسیژن چهار سیم پژو ۴۰۵ و سمند',
            'slug': 'oxygen-sensor-405',
            'category': cat_sensor,
            'part_number': 'GL-SN-402',
            'brand': 'اپتیما',
            'price': 1350000,
            'discount_price': 1190000,
            'stock': 8,
            'low_stock_limit': 5,
            'short_description': 'سنسور اکسیژن دقیق برای تنظیم نسبت سوخت و هوا',
            'description': 'این سنسور اطلاعات میزان اکسیژن گازهای خروجی را به ECU ارسال می‌کند و نقش مستقیمی در کاهش مصرف سوخت دارد.',
            'is_featured': True,
            'cars': [p405, samand],
        },
        {
            'name': 'فیوز مینیاتوری خودرو بسته ۱۰ عددی',
            'slug': 'car-fuse-pack-10',
            'category': cat_relay,
            'part_number': 'GL-FS-105',
            'brand': 'ایمن',
            'price': 95000,
            'discount_price': 79000,
            'stock': 25,
            'low_stock_limit': 5,
            'short_description': 'فیوزهای مینیاتوری استاندارد ۱۰ تا ۳۰ آمپر',
            'description': 'محافظت از مدارهای برقی خودرو در برابر اتصال کوتاه و اضافه بار.',
            'is_featured': False,
            'cars': [pride, p206, samand, tiba],
        },
        {
            'name': 'وایر شمع تیبا و ساینا (ست کامل ۴ عددی)',
            'slug': 'spark-plug-wire-tiba',
            'category': cat_wiring,
            'part_number': 'GL-WR-308',
            'brand': 'برند اصل',
            'price': 520000,
            'discount_price': None,
            'stock': 0,
            'low_stock_limit': 5,
            'short_description': 'وایر شمع با مقاومت مناسب و انتقال بدون افت جرقه',
            'description': 'ست کامل وایر شمع مخصوص موتورهای سه سیلندر و چهار سیلندر سایپا.',
            'is_featured': False,
            'cars': [tiba],
        },
        {
            'name': 'دینام ۹۰ آمپر پژو ۲۰۶ و شاهین',
            'slug': 'alternator-90a-206-shahin',
            'category': cat_power,
            'part_number': 'GL-AL-501',
            'brand': 'اصلی',
            'price': 6800000,
            'discount_price': 6450000,
            'stock': 3,
            'low_stock_limit': 5,
            'short_description': 'دینام ۹۰ آمپر با رگولاتور و بالشتک نو',
            'description': 'تأمین‌کننده برق خودرو و شارژ باتری با بازدهی بالا و ضمانت سلامت.',
            'is_featured': True,
            'cars': [p206, shahin],
        },
        {
            'name': 'لامپ مه‌شکن جلو H11 وایت لایت',
            'slug': 'fog-light-h11',
            'category': cat_lighting,
            'part_number': 'GL-LP-601',
            'brand': 'فیلیپس',
            'price': 640000,
            'discount_price': 590000,
            'stock': 14,
            'low_stock_limit': 5,
            'short_description': 'لامپ مه‌شکن با نور سفید و دید عالی در باران و مه',
            'description': 'قدرت نوردهی بالا و عمر مفید طولانی برای رانندگی شبانه ایمن.',
            'is_featured': False,
            'cars': [p206, shahin, samand],
        },
    ]

    for item in products_data:
        cars = item.pop('cars')
        product, created = Product.objects.get_or_create(
            slug=item['slug'],
            defaults=item
        )
        if created:
            product.car_models.set(cars)


def unseed_initial_data(apps, schema_editor):
    Product = apps.get_model('shop', 'Product')
    Product.objects.all().delete()


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='CarModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='نام خودرو')),
                ('slug', models.SlugField(blank=True, max_length=140, unique=True, verbose_name='اسلاگ')),
                ('brand', models.CharField(default='ایران‌خودرو / سایپا', max_length=100, verbose_name='شرکت سازنده')),
            ],
            options={
                'verbose_name': 'مدل خودرو',
                'verbose_name_plural': 'مدل‌های خودرو',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='نام دسته‌بندی')),
                ('slug', models.SlugField(blank=True, max_length=140, unique=True, verbose_name='اسلاگ')),
                ('description', models.TextField(blank=True, verbose_name='توضیحات')),
                ('icon', models.CharField(blank=True, default='⚡', max_length=50, verbose_name='آیکون')),
            ],
            options={
                'verbose_name': 'دسته‌بندی',
                'verbose_name_plural': 'دسته‌بندی‌ها',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Order',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=150, verbose_name='نام و نام خانوادگی')),
                ('phone', models.CharField(max_length=20, verbose_name='شماره تماس')),
                ('address', models.TextField(verbose_name='آدرس کامل')),
                ('postal_code', models.CharField(blank=True, max_length=20, verbose_name='کد پستی')),
                ('note', models.CharField(blank=True, max_length=255, verbose_name='یادداشت')),
                ('total_price', models.PositiveIntegerField(verbose_name='مبلغ کل (تومان)')),
                ('status', models.CharField(choices=[('pending', 'در انتظار بررسی'), ('processing', 'در حال پردازش'), ('shipped', 'ارسال شده'), ('delivered', 'تحویل شده'), ('cancelled', 'لغو شده')], default='pending', max_length=20, verbose_name='وضعیت سفارش')),
                ('is_paid', models.BooleanField(default=False, verbose_name='پرداخت شده')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')),
            ],
            options={
                'verbose_name': 'سفارش',
                'verbose_name_plural': 'سفارش‌ها',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200, verbose_name='نام قطعه')),
                ('slug', models.SlugField(blank=True, max_length=220, unique=True, verbose_name='اسلاگ')),
                ('part_number', models.CharField(blank=True, max_length=100, verbose_name='کد فنی قطعه')),
                ('brand', models.CharField(default='اصلی', max_length=100, verbose_name='برند سازنده')),
                ('price', models.PositiveIntegerField(verbose_name='قیمت (تومان)')),
                ('discount_price', models.PositiveIntegerField(blank=True, null=True, verbose_name='قیمت با تخفیف (تومان)')),
                ('stock', models.PositiveIntegerField(default=10, verbose_name='موجودی انبار')),
                ('low_stock_limit', models.PositiveIntegerField(default=5, verbose_name='حد هشدار کمبود موجودی')),
                ('short_description', models.CharField(blank=True, max_length=255, verbose_name='توضیح کوتاه')),
                ('description', models.TextField(blank=True, verbose_name='توضیحات کامل')),
                ('image', models.ImageField(blank=True, null=True, upload_to='products/', verbose_name='تصویر')),
                ('image_url', models.URLField(blank=True, verbose_name='لینک تصویر خارجی')),
                ('is_active', models.BooleanField(default=True, verbose_name='فعال')),
                ('is_featured', models.BooleanField(default=False, verbose_name='ویژه')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')),
                ('car_models', models.ManyToManyField(blank=True, related_name='products', to='shop.carmodel', verbose_name='خودروهای سازگار')),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='products', to='shop.category', verbose_name='دسته‌بندی')),
            ],
            options={
                'verbose_name': 'محصول',
                'verbose_name_plural': 'محصولات',
                'ordering': ['-is_featured', '-created_at'],
            },
        ),
        migrations.CreateModel(
            name='OrderItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('product_name', models.CharField(max_length=200, verbose_name='نام محصول')),
                ('price', models.PositiveIntegerField(verbose_name='قیمت واحد (تومان)')),
                ('quantity', models.PositiveIntegerField(default=1, verbose_name='تعداد')),
                ('order', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='shop.order', verbose_name='سفارش')),
                ('product', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='shop.product', verbose_name='محصول')),
            ],
            options={
                'verbose_name': 'آیتم سفارش',
                'verbose_name_plural': 'آیتم‌های سفارش',
            },
        ),
        migrations.RunPython(seed_initial_data, unseed_initial_data),
    ]