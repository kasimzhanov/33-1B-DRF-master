from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

from  django.shortcuts import  get_object_or_404
from rest_framework.generics import CreateAPIView

from app.product import serializers
from app.product.models import Product, ProductImage
from app.product.serializers import ProductSerializer,ProductDetailSerializer

class ProductListAPIView(APIView):
    def get(self, request):
        cache_key = 'product_list'
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data, status=status.HTTP_200_OK)
          
        products = (
            Product.objects
            .select_related('category', 'model')
            .prefetch_related('images')
            .order_by("-created_at")
        )
        serializer = ProductSerializer(products, many=True)
        cache.set(cache_key, serializer.data, timeout=60*2) 
        return Response(serializer.data, status=status.HTTP_200_OK) 

    def post(self, request):
        serializer = ProductDetailSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            cache.delete('product_list')
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)
class ProductDetailAPIView(APIView):
    def get_object(self, uuid):
       return get_object_or_404(Product.objects.select_related('category', 'model').
                                prefetch_related('images'), uuid=uuid
                                
                                )

    def get(self, request, uuid):
       serializer = ProductDetailSerializer(self.get_object(uuid))
       return Response(serializer.data)
    
    def put(self, request, uuid):
         product = self.get_object(uuid)
         serializer = ProductDetailSerializer(product, data=request.data)
         if serializer.is_valid():
              serializer.save()
              cache.delete('product_list')
              return Response(serializer.data)
         return Response(serializer.errors, status=400)
    
    def patch(self, request, uuid):
         product = self.get_object(uuid)
         serializer = ProductDetailSerializer(product, data=request.data, partial=True)
         if serializer.is_valid():
              serializer.save()
              cache.delete('product_list')
              return Response(serializer.data)
         return Response(serializer.errors, status=400)

    def delete(self, request, uuid):
        self.get_object(uuid).delete()
        cache.delete('product_list')
        return Response(status=204)




class ProductCreateSerializer(serializers.ModelSerializer):
    images = serializers.ListField(
        child=serializers.ImageField(), write_only=True, required=False
    )

    class Meta:
        model = Product
        fields = ['images','title','description','price','size','category','model']



    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Название должно содержать не менее 3 символов.")
        return value
еекук
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Цена должна быть положительной.")
        return value



    def validate_size(self, value):
        if len(value) > 10:
            raise serializers.ValidationError("Размер не должен превышать 10 символов.")
        return value

    def validate(self, attrs):
        category = attrs.get("category")
        model = attrs.get("model")

        if model and category and model.category != category:
            raise serializers.ValidationError("Модель не соответствует категории.")

        return attrs
    еукее

    def create(self, validated_data):
        images_data = validated_data.pop('images', [])
        product = Product.objects.create(**validated_data)

        for img in images_data:
            ProductImage.objects.create(product=product, image=img)

        return product
кеукеуке