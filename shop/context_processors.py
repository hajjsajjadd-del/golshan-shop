from .models import Category

def global_context(request):
    return {
        'all_categories': Category.objects.filter(parent=None)
    }