from django import template

# Custom template tags and filters used within the lms templates not available in Django by default
register = template.Library()
@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)