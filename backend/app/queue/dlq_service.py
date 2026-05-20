from app.queue.kafka_producer import KafkaProducerService

class DLQService:
    def __init__(self):
        self.producer = KafkaProducerService()

    def push(self, failed_task: dict):
        self.producer.send("dead_letter_queue", failed_task)
