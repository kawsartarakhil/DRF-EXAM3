import django_filters
from .models import *

class CategoryFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name",lookup_expr="icontains")


class CourseFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name",lookup_expr="icontains")
    author = django_filters.CharFilter(field_name="author__username",lookup_expr="icontains")