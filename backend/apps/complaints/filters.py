



import django_filters
from .models import Complaint


class ComplaintFilter(django_filters.FilterSet):
    class Meta:
        model = Complaint
        fields = {
            "status": ["exact"],
            "created_at": ["date__gte", "date__lte"],
        }