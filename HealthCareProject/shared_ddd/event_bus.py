"""
shared_ddd/event_bus.py - RabbitMQ Event Bus for Inter-Service Communication
Implements the Event-Driven Architecture pattern for Microservices.
Supports both RabbitMQ (production) and InMemory (development/testing).
"""

import json
import logging
from abc import ABC, abstractmethod
from typing import Callable, Dict, List, Optional
from dataclasses import asdict
from datetime import datetime

logger = logging.getLogger(__name__)


class EventBusConfig:
    """Configuration for RabbitMQ event bus"""

    def __init__(self,
                 rabbitmq_url: str = "amqp://guest:guest@rabbitmq:5672/",
                 exchange_name: str = "healthcare_events",
                 prefetch_count: int = 10,
                 auto_ack: bool = False):
        self.rabbitmq_url = rabbitmq_url
        self.exchange_name = exchange_name
        self.prefetch_count = prefetch_count
        self.auto_ack = auto_ack


class IEventPublisher(ABC):
    """Interface for event publishing (Dependency Inversion)"""

    @abstractmethod
    def publish(self, event, routing_key: Optional[str] = None) -> None:
        pass

    @abstractmethod
    def publish_batch(self, events: list) -> None:
        pass


class IEventSubscriber(ABC):
    """Interface for event subscribing"""

    @abstractmethod
    def subscribe(self, event_type: str, handler: Callable) -> None:
        pass

    @abstractmethod
    def start_listening(self) -> None:
        pass

    @abstractmethod
    def stop_listening(self) -> None:
        pass


class RabbitMQEventPublisher(IEventPublisher):
    """RabbitMQ implementation — Topic Exchange for flexible routing"""

    def __init__(self, config: EventBusConfig):
        self.config = config
        self.connection = None
        self.channel = None
        self._connect()

    def _connect(self):
        try:
            import pika
            from pika.exceptions import AMQPConnectionError
            connection_params = pika.URLParameters(self.config.rabbitmq_url)
            self.connection = pika.BlockingConnection(connection_params)
            self.channel = self.connection.channel()
            self.channel.exchange_declare(
                exchange=self.config.exchange_name,
                exchange_type='topic',
                durable=True
            )
            logger.info(f"EventBus Publisher connected to RabbitMQ")
        except Exception as e:
            logger.warning(f"RabbitMQ not available, events will be logged only: {e}")
            self.channel = None

    def publish(self, event, routing_key: Optional[str] = None) -> None:
        if routing_key is None:
            routing_key = event.__class__.__name__

        event_data = self._serialize(event)

        if self.channel:
            try:
                import pika
                self.channel.basic_publish(
                    exchange=self.config.exchange_name,
                    routing_key=routing_key,
                    body=event_data,
                    properties=pika.BasicProperties(
                        content_type='application/json',
                        delivery_mode=2  # persistent
                    )
                )
                logger.info(f"Published event: {routing_key}")
            except Exception as e:
                logger.error(f"Failed to publish event: {e}")
        else:
            logger.info(f"[DRY-RUN] Event: {routing_key} → {event_data[:200]}")

    def publish_batch(self, events: list) -> None:
        for event in events:
            self.publish(event)

    def _serialize(self, event) -> str:
        d = asdict(event) if hasattr(event, '__dataclass_fields__') else event.__dict__
        safe = {}
        for k, v in d.items():
            if isinstance(v, datetime):
                safe[k] = v.isoformat()
            else:
                safe[k] = v
        return json.dumps(safe, ensure_ascii=False)

    def close(self):
        if self.connection and not self.connection.is_closed:
            self.connection.close()


class RabbitMQEventSubscriber(IEventSubscriber):
    """RabbitMQ subscriber with per-service queue"""

    def __init__(self, config: EventBusConfig, service_name: str):
        self.config = config
        self.service_name = service_name
        self.queue_name = f"{service_name}_events_queue"
        self.handlers: Dict[str, List[Callable]] = {}
        self.connection = None
        self.channel = None
        self._connect()

    def _connect(self):
        try:
            import pika
            params = pika.URLParameters(self.config.rabbitmq_url)
            self.connection = pika.BlockingConnection(params)
            self.channel = self.connection.channel()
            self.channel.exchange_declare(
                exchange=self.config.exchange_name,
                exchange_type='topic', durable=True
            )
            self.channel.queue_declare(queue=self.queue_name, durable=True)
            self.channel.basic_qos(prefetch_count=self.config.prefetch_count)
            logger.info(f"Subscriber '{self.service_name}' connected")
        except Exception as e:
            logger.warning(f"RabbitMQ subscriber failed: {e}")
            self.channel = None

    def subscribe(self, event_type: str, handler: Callable) -> None:
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
        if self.channel:
            self.channel.queue_bind(
                exchange=self.config.exchange_name,
                queue=self.queue_name,
                routing_key=event_type
            )
        logger.info(f"Subscribed: {self.service_name} → {event_type}")

    def start_listening(self) -> None:
        if not self.channel:
            return
        def on_message(ch, method, properties, body):
            try:
                data = json.loads(body)
                event_type = method.routing_key
                for handler in self.handlers.get(event_type, []):
                    handler(data)
                if not self.config.auto_ack:
                    ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as e:
                logger.error(f"Event processing error: {e}")
                if not self.config.auto_ack:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

        self.channel.basic_consume(
            queue=self.queue_name,
            on_message_callback=on_message,
            auto_ack=self.config.auto_ack
        )
        self.channel.start_consuming()

    def stop_listening(self) -> None:
        if self.channel:
            self.channel.stop_consuming()

    def close(self):
        self.stop_listening()
        if self.connection and not self.connection.is_closed:
            self.connection.close()


class InMemoryEventBus(IEventPublisher, IEventSubscriber):
    """In-memory event bus for development and testing"""

    def __init__(self):
        self.handlers: Dict[str, List[Callable]] = {}
        self.published_events: list = []

    def publish(self, event, routing_key: Optional[str] = None) -> None:
        if routing_key is None:
            routing_key = event.__class__.__name__
        self.published_events.append((routing_key, event))
        d = asdict(event) if hasattr(event, '__dataclass_fields__') else event.__dict__
        for handler in self.handlers.get(routing_key, []):
            handler(d)

    def publish_batch(self, events: list) -> None:
        for e in events:
            self.publish(e)

    def subscribe(self, event_type: str, handler: Callable) -> None:
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)

    def start_listening(self) -> None:
        pass  # No-op for in-memory

    def stop_listening(self) -> None:
        pass


class EventBusFactory:
    """Factory: returns RabbitMQ or InMemory based on availability"""

    _publisher = None
    _subscriber = None
    _config = None

    @classmethod
    def initialize(cls, config: EventBusConfig = None):
        cls._config = config or EventBusConfig()

    @classmethod
    def get_publisher(cls) -> IEventPublisher:
        if cls._publisher is None:
            if cls._config is None:
                cls._config = EventBusConfig()
            try:
                cls._publisher = RabbitMQEventPublisher(cls._config)
            except Exception:
                cls._publisher = InMemoryEventBus()
        return cls._publisher

    @classmethod
    def get_subscriber(cls, service_name: str) -> IEventSubscriber:
        if cls._subscriber is None:
            if cls._config is None:
                cls._config = EventBusConfig()
            try:
                cls._subscriber = RabbitMQEventSubscriber(cls._config, service_name)
            except Exception:
                cls._subscriber = InMemoryEventBus()
        return cls._subscriber

    @classmethod
    def cleanup(cls):
        if hasattr(cls._publisher, 'close'):
            cls._publisher.close()
        if hasattr(cls._subscriber, 'close'):
            cls._subscriber.close()
        cls._publisher = None
        cls._subscriber = None
