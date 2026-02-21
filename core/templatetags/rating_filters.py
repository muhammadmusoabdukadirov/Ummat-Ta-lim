from django import template

register = template.Library()

@register.filter(name='get_star_rating')
def get_star_rating(value):
    """
    Raqamni yulduzchalar ko'rinishiga o'zgartiradi
    Masalan: 3 -> ★★★☆☆
    """
    try:
        value = int(value)
        if value < 1 or value > 5:
            return "❌"
        
        stars = "★" * value + "☆" * (5 - value)
        return stars
    except (ValueError, TypeError):
        return "❌"