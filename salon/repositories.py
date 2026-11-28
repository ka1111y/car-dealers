from abc import ABC, abstractmethod

from .models import Car, Dealer


class CarRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def get_by_id(self, car_id):
        pass

    @abstractmethod
    def add(self, data):
        pass

    @abstractmethod
    def update(self, car_id, data):
        pass

    @abstractmethod
    def delete(self, car_id):
        pass


class DealerRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def get_by_id(self, dealer_id):
        pass

    @abstractmethod
    def add(self, data):
        pass

    @abstractmethod
    def update(self, dealer_id, data):
        pass

    @abstractmethod
    def delete(self, dealer_id):
        pass


class CarRepository(CarRepositoryInterface):
    def get_all(self):
        return Car.objects.all()

    def get_by_id(self, car_id):
        return Car.objects.filter(id=car_id).first()

    def add(self, data):
        return Car.objects.create(**data)

    def update(self, car_id, data):
        car = self.get_by_id(car_id)

        if car is None:
            return False

        for field, value in data.items():
            setattr(car, field, value)

        car.save()
        return True

    def delete(self, car_id):
        car = self.get_by_id(car_id)

        if car is None:
            return False

        car.delete()
        return True


class DealerRepository(DealerRepositoryInterface):
    def get_all(self):
        return Dealer.objects.all()

    def get_by_id(self, dealer_id):
        return Dealer.objects.filter(id=dealer_id).first()

    def add(self, data):
        return Dealer.objects.create(**data)

    def update(self, dealer_id, data):
        dealer = self.get_by_id(dealer_id)

        if dealer is None:
            return False

        for field, value in data.items():
            setattr(dealer, field, value)

        dealer.save()
        return True

    def delete(self, dealer_id):
        dealer = self.get_by_id(dealer_id)

        if dealer is None:
            return False

        if dealer.cars.exists():
            return False

        dealer.delete()
        return True