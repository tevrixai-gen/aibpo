import psutil
from app.queue.kafka_consumer import KafkaConsumerService
import logging

logger = logging.getLogger(__name__)

class AutoScaler:
    def __init__(self):
        self.consumer = KafkaConsumerService("call_tasks")

    def get_queue_lag(self) -> int:
        # In a real Kafka setup, you would check consumer offsets vs log end offsets
        # This is a placeholder for that logic
        return 0

    def check(self):
        cpu = psutil.cpu_percent(interval=1)
        queue_lag = self.get_queue_lag()

        logger.info(f"AutoScaler metrics: CPU {cpu}%, Queue Lag {queue_lag}")

        if queue_lag > 100:
            self.scale_workers(2)

        if cpu > 80:
            self.scale_workers(1)

    def scale_workers(self, count: int):
        # Implementation to spin up more pods/processes
        logger.info(f"Scaling workers: +{count}")
        print(f"Scaling workers: +{count}")
