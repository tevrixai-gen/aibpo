from app.kafka.consumer import consumer


def process_payment_event(payload: dict):
    print("Processing payment event", payload)


for message in consumer:
    if message.topic == "payment-events":
        process_payment_event(message.value)