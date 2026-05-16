from django import template
from ..models import Category, Tag

register = template.Library()

@register.inclusion_tag('core/categories_list.html')
def show_categories(cat_selected_id=0):
    categories = Category.objects.all()
    return {'categories': categories, 'cat_selected': cat_selected_id}

@register.inclusion_tag('core/list_tags.html')
def show_all_tags():
    tags = Tag.objects.all()
    return {'tags': tags}