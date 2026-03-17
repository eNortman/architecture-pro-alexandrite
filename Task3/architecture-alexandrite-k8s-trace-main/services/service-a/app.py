import os
import requests
from flask import Flask
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

# 1. Настройка OpenTelemetry
resource = Resource.create({"service.name": "service-a"})
provider = TracerProvider(resource=resource)
# Адрес коллектора Jaeger (из  k8s сервиса)
otlp_exporter = OTLPSpanExporter(endpoint="http://simplest-collector:4317", insecure=True)
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
trace.set_tracer_provider(provider)

app = Flask(__name__)
# 2. Автоматическая инструментация
FlaskInstrumentor().instrument_app(app)
RequestsInstrumentor().instrument()

@app.route('/')
def hello():
    # Вызов Service B 
    resp = requests.get("http://service-b:8080/data")
    return f"Service A -> {resp.text}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)