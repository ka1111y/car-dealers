
import json
import logging

import pika
from django.conf import settings


logger = logging.getLogger(__name__)


class RabbitMQEventPublisher:
    EXCHANGE_NAME = "cars_events_exchange"
    QUEUE_NAME = "cars_events_queue"
    ROUTING_KEY = "cars.events"

    def __init__(self):
        self.host = getattr(settings, "RABBITMQ_HOST", "localhost")
        self.port = getattr(settings, "RABBITMQ_PORT", 5672)
        self.username = getattr(settings, "RABBITMQ_USERNAME", "guest")
        self.password = getattr(settings, "RABBITMQ_PASSWORD", "guest")

    def publish(self, event_type, car):
        message = {
            "eventType": event_type,
            "car": {
                "id": car.id,
                "firm": car.firm,
                "model": car.model,
                "year": car.year,
                "power": car.power,
                "color": car.color,
                "price": str(car.price),
                "dealer": car.dealer_id,
            },
        }

        try:
            credentials = pika.PlainCredentials(
                self.username,
                self.password,
            )

            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=self.host,
                    port=self.port,
                    credentials=credentials,
                    connection_attempts=1,
                    socket_timeout=3,
                )
            )

            channel = connection.channel()

            channel.exchange_declare(
                exchange=self.EXCHANGE_NAME,
                exchange_type="direct",
                durable=True,
            )

            channel.queue_declare(
                queue=self.QUEUE_NAME,
                durable=True,
            )

            channel.queue_bind(
                exchange=self.EXCHANGE_NAME,
                queue=self.QUEUE_NAME,
                routing_key=self.ROUTING_KEY,
            )

            channel.basic_publish(
                exchange=self.EXCHANGE_NAME,
                routing_key=self.ROUTING_KEY,
                body=json.dumps(message, ensure_ascii=False),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json",
                ),
            )

            connection.close()

        except (pika.exceptions.AMQPError, OSError, ValueError):
            logger.exception(
                "Не удалось отправить событие %s в RabbitMQ",
                event_type,
            )
