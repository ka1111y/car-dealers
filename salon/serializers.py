from rest_framework import serializers
from .models import Car, Dealer


class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = "__all__"


class DealerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dealer
        fields = "__all__"


class CarInputSerializer(serializers.ModelSerializer):
    firm = serializers.CharField(max_length=100)
    model = serializers.CharField(max_length=100)
    color = serializers.CharField(max_length=50)

    year = serializers.IntegerField(min_value=1886, max_value=2100)
    power = serializers.IntegerField(min_value=1, max_value=2000)
    price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
    )

    dealer = serializers.PrimaryKeyRelatedField(
        queryset=Dealer.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Car
        fields = [
            "firm",
            "model",
            "year",
            "power",
            "color",
            "price",
            "dealer",
        ]


class DealerInputSerializer(serializers.ModelSerializer):
    city = serializers.CharField(max_length=100)
    address = serializers.CharField(max_length=255, required=False, allow_blank=True)
    area = serializers.CharField(max_length=100, required=False, allow_blank=True)
    rating = serializers.DecimalField(
        max_digits=3,
        decimal_places=1,
        min_value=0,
        max_value=5,
        required=False,
    )

    class Meta:
        model = Dealer
        fields = [
            "name",
            "city",
            "address",
            "area",
            "rating",
        ]