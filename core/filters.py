import django_filters
from .models import *

class CategoryFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name",lookup_expr="icontains")
    class Meta:
        model = Category
        fields = ["name"]


class CourseFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name",lookup_expr="icontains")
    author = django_filters.CharFilter(field_name="author__username",lookup_expr="icontains")
    min_price = django_filters.NumberFilter(field_name="price",lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price",lookup_expr="lte")
    category = django_filters.NumberFilter(field_name="category__id")

    class Meta:
        model = Course
        fields = ["name","author","min_price","max_price","category","status"]
