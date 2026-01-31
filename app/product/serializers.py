from rest_framework import serializers

from app.product.models import Category, Models, Product, ProductImage

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'title']

class ModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Models
        fields = ['id', 'title']
class ProductSerializer(serializers.ModelSerializer):
    first_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id",
                   "title",
                   "description", 
                   "price",
                   "first_image"
                ]


    def get_first_image(self, obj):
        first_image = obj.images.first()
        if first_image:
            return first_image.image.url
        return None

class ProductDetailSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    category_title = serializers.CharField(source="category.title", read_only=True)
    model_title = serializers.CharField(source="model.title", read_only=True)

    class Meta:
        model = Product
        fields = ["id","uuid",
                  "description","title",
                   "model","category",
                   "price","created_at",
                   "size","is_active",
                   "is_favorite","images",
                   "model_title", "category_title"
                   ]
