
from .repositories import CarRepositoryInterface
from .events import RabbitMQEventPublisher


class EventPublishingCarRepository(CarRepositoryInterface):
    def __init__(self, repository, publisher):
        self.repository = repository
        self.publisher = publisher

    def get_all(self):
        return self.repository.get_all()

    def get_by_id(self, car_id):
        return self.repository.get_by_id(car_id)

    def add(self, data):
        car = self.repository.add(data)

        self.publisher.publish("CREATE", car)

        return car

    def update(self, car_id, data):
        updated = self.repository.update(car_id, data)

        if updated:
            car = self.repository.get_by_id(car_id)
            self.publisher.publish("UPDATE", car)

        return updated

    def delete(self, car_id):
        car = self.repository.get_by_id(car_id)

        if car is None:
            return False

        deleted = self.repository.delete(car_id)

        if deleted:
            self.publisher.publish("DELETE", car)

        return deleted
