# فروشگاه قطعات برق خودرو گلشن (Django)

فروشگاه سبک و شیک قطعات برق خودرو با تم سفید و سرمه‌ای + پنل مدیریت داشبورددار با هشدار کمبود موجودی.

## اجرا
```bash
python -m venv venv
source venv/bin/activate  # ویندوز: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
