import os

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter


def setup_tracing(service_name):

    provider = TracerProvider(
        resource=Resource.create({
            "service.name": service_name
        })
    )

    exporter = OTLPSpanExporter(
        endpoint=os.getenv(
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
            "http://localhost:4318/v1/traces"
        )
    )

    provider.add_span_processor(
        BatchSpanProcessor(exporter)
    )

    return provider.get_tracer(service_name)