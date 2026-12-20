from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'address', 'postal_code', 'note']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً علی رضایی'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09123456789', 'dir': 'ltr'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'استان، شهر، خیابان، پلاک و واحد'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'کد پستی ۱۰ رقمی', 'dir': 'ltr'}),
            'note': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'توضیحات تکمیلی (اختیاری)'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if len(phone) < 10:
            raise forms.ValidationError('شماره تماس معتبر وارد کنید.')
        return phone


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        label='نام شما',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام و نام خانوادگی'})
    )
    phone = forms.CharField(
        max_length=20,
        label='شماره تماس',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09123456789', 'dir': 'ltr'})
    )
    subject = forms.CharField(
        max_length=150,
        label='موضوع',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً استعلام قطعه برقی خاص'})
    )
    message = forms.CharField(
        label='پیام',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'جزئیات خودرو و قطعه مورد نیاز را بنویسید...'})
    )