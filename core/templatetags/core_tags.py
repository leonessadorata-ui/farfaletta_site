from django import template
from core.models import Tag

register = template.Library()

@register.inclusion_tag('core/list_tags.html')
def show_all_tags():
    return {'tags': Tag.objects.all()}