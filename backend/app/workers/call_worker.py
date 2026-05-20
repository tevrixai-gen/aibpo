from app.kafka.consumer import consumer


def process_call_event(payload: dict):
    print("Processing call event", payload)


for message in consumer:
    if message.topic == "call-events":
        process_call_event(message.value)