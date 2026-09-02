import django_filters
from .models import Document

class DocumentFilter(django_filters.FilterSet):
    created_at__gte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_at__lte = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    search = django_filters.CharFilter(field_name='original_filename', lookup_expr='icontains')

    class Meta:
        model = Document
        fields = ['status', 'category', 'document_type', 'owner', 'organization']
