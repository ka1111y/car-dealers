
from .repositories import CarRepository
from .events import RabbitMQEventPublisher
from .event_repository import EventPublishingCarRepository


def get_car_repository():
    repository = CarRepository()
    publisher = RabbitMQEventPublisher()

    return EventPublishingCarRepository(
        repository=repository,
        publisher=publisher,
    )
