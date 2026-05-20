import uuid
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

def generate_trace_id():
    return str(uuid.uuid4())

def trace_call(name: str):
    return tracer.start_as_current_span(name)