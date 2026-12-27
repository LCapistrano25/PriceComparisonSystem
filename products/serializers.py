from rest_framework import serializers
from core.mixins.serializers import AuditSerializerMixin
from products.models import Product, ProductPlatform, PriceAlert, PriceHistory

class ProductSerializer(AuditSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']

class ProductPlatformSerializer(AuditSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = ProductPlatform
        fields = ['id', 'product', 'platform', 'url', 'current_price', 'last_checked_at', 'created_at', 'updated_at']
        read_only_fields = ['current_price', 'last_checked_at']

class PriceAlertSerializer(AuditSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = PriceAlert
        fields = ['id', 'product_platform', 'channel', 'min_price', 'max_price', 'created_at', 'updated_at']

class PriceHistorySerializer(AuditSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = PriceHistory
        fields = ['id', 'product_platform', 'price', 'last_checked_at', 'created_at', 'updated_at']