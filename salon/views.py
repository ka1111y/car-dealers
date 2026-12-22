
from django.urls import reverse # позволяет получить URL по имени маршрута

from rest_framework.views import APIView # базовый класс для создания API-представлений
from rest_framework.response import Response # формирует HTTP-ответ, в том числе с JSON-данными
from rest_framework import status # содержит именованные HTTP-коды: HTTP_200_OK, HTTP_404_NOT_FOUND и другие

from drf_spectacular.utils import extend_schema, OpenApiResponse

from .serializers import (
    CarSerializer,
    DealerSerializer,
    CarInputSerializer,
    DealerInputSerializer,
)
from .repository_factory import get_car_repository
from .repositories import DealerRepository


def validate_request_data(request):
    if not isinstance(request.data, dict):
        return Response(
            {"detail": "Тело запроса должно быть JSON-объектом."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if "id" in request.data:
        return Response(
            {"id": ["Идентификатор не должен передаваться клиентом."]},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return None


class CarListView(APIView):
    @extend_schema(
        operation_id="list_cars",
        responses={200: CarSerializer(many=True)},
    )
    def get(self, request):
        repository = get_car_repository()
        cars = repository.get_all()

        serializer = CarSerializer(cars, many=True) # Сериализатор преобразует объекты в формат, пригодный для отправки через API
        return Response(serializer.data, status=status.HTTP_200_OK) # Клиент получает данные в JSON и статус 200 OK

    @extend_schema(
        operation_id="create_car",
        request=CarInputSerializer,
        responses={
            201: CarSerializer,
            400: OpenApiResponse(description="Некорректные данные."),
        },
    )
    def post(self, request):
        error_response = validate_request_data(request)
        if error_response:
            return error_response

        input_serializer = CarInputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        repository = get_car_repository()
        car = repository.add(input_serializer.validated_data)

        serializer = CarSerializer(car)
        location = reverse("car-detail", kwargs={"car_id": car.id})

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers={"Location": request.build_absolute_uri(location)},
        )


class CarDetailView(APIView):
    @extend_schema(
        operation_id="retrieve_car",
        responses={
            200: CarSerializer,
            404: OpenApiResponse(description="Автомобиль не найден."),
        },
    )
    def get(self, request, car_id):
        repository = get_car_repository()
        car = repository.get_by_id(car_id)

        if car is None:
            return Response(
                {"detail": "Автомобиль не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = CarSerializer(car)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        operation_id="update_car",
        request=CarInputSerializer,
        responses={
            204: OpenApiResponse(description="Автомобиль обновлён."),
            400: OpenApiResponse(description="Некорректные данные."),
            404: OpenApiResponse(description="Автомобиль не найден."),
        },
    )
    def put(self, request, car_id):
        error_response = validate_request_data(request)
        if error_response:
            return error_response

        repository = get_car_repository()
        car = repository.get_by_id(car_id)

        if car is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        required_fields = {
            "firm", "model", "year", "power",
            "color", "price", "dealer",
        }

        if not required_fields.issubset(request.data.keys()):
            return Response(
                {"detail": "Для замены необходимо передать все поля автомобиля."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        input_serializer = CarInputSerializer(
            instance=car,
            data=request.data,
        )
        input_serializer.is_valid(raise_exception=True)

        repository.update(car_id, input_serializer.validated_data)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        operation_id="delete_car",
        responses={
            204: OpenApiResponse(description="Автомобиль удалён."),
            404: OpenApiResponse(description="Автомобиль не найден."),
        },
    )
    def delete(self, request, car_id):
        repository = get_car_repository()
        deleted = repository.delete(car_id)

        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)

        return Response(status=status.HTTP_204_NO_CONTENT)


class DealerListView(APIView):
    @extend_schema(
        operation_id="list_dealers",
        responses={200: DealerSerializer(many=True)},
    )
    def get(self, request):
        repository = DealerRepository()
        dealers = repository.get_all()

        serializer = DealerSerializer(dealers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        operation_id="create_dealer",
        request=DealerInputSerializer,
        responses={
            201: DealerSerializer,
            400: OpenApiResponse(description="Некорректные данные."),
        },
    )
    def post(self, request):
        error_response = validate_request_data(request)
        if error_response:
            return error_response

        input_serializer = DealerInputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        repository = DealerRepository()
        dealer = repository.add(input_serializer.validated_data)

        serializer = DealerSerializer(dealer)
        location = reverse("dealer-detail", kwargs={"dealer_id": dealer.id})

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers={"Location": request.build_absolute_uri(location)},
        )


class DealerDetailView(APIView):
    @extend_schema(
        operation_id="retrieve_dealer",
        responses={
            200: DealerSerializer,
            404: OpenApiResponse(description="Дилер не найден."),
        },
    )
    def get(self, request, dealer_id):
        repository = DealerRepository()
        dealer = repository.get_by_id(dealer_id)

        if dealer is None:
            return Response(
                {"detail": "Дилер не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = DealerSerializer(dealer)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        operation_id="update_dealer",
        request=DealerInputSerializer,
        responses={
            204: OpenApiResponse(description="Дилер обновлён."),
            400: OpenApiResponse(description="Некорректные данные."),
            404: OpenApiResponse(description="Дилер не найден."),
        },
    )
    def put(self, request, dealer_id):
        error_response = validate_request_data(request)
        if error_response:
            return error_response

        repository = DealerRepository()
        dealer = repository.get_by_id(dealer_id)

        if dealer is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        required_fields = {
            "name", "city", "address", "area", "rating",
        }

        if not required_fields.issubset(request.data.keys()):
            return Response(
                {"detail": "Для замены необходимо передать все поля дилера."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        input_serializer = DealerInputSerializer(
            instance=dealer,
            data=request.data,
        )
        input_serializer.is_valid(raise_exception=True)

        repository.update(dealer_id, input_serializer.validated_data)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        operation_id="delete_dealer",
        responses={
            204: OpenApiResponse(description="Дилер удалён."),
            404: OpenApiResponse(description="Дилер не найден."),
            409: OpenApiResponse(description="У дилера есть автомобили."),
        },
    )
    def delete(self, request, dealer_id):
        repository = DealerRepository()
        dealer = repository.get_by_id(dealer_id)

        if dealer is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if dealer.cars.exists():
            return Response(
                {"detail": "Нельзя удалить дилера, у которого есть автомобили."},
                status=status.HTTP_409_CONFLICT,
            )

        repository.delete(dealer_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
