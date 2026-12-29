import time

from fastapi import Request, Response
from prometheus_client import (
    CollectorRegistry,
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST
)


class ServiceMetrics:

    def __init__(self, app, route):

        self.registry = CollectorRegistry()

        self.requests = Counter(
            "mlops_http_requests_total",
            "Total HTTP requests",
            ["route", "status"],
            registry=self.registry
        )

        self.latency = Histogram(
            "mlops_http_request_duration_seconds",
            "HTTP request duration",
            ["route", "status_class"],
            buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 15, 30, 60, 120),
            registry=self.registry
        )

        self.in_flight = Gauge(
            "mlops_http_in_flight_requests",
            "Requests currently being processed",
            ["route"],
            registry=self.registry
        )

        for status in ("200", "400", "422", "500", "502", "504"):
            self.requests.labels(route, status)

        for status_class in ("2xx", "4xx", "5xx"):
            self.latency.labels(route, status_class)

        self.in_flight.labels(route).set(0)

        @app.get("/metrics", include_in_schema=False)
        def metrics():
            return Response(
                generate_latest(self.registry),
                media_type=CONTENT_TYPE_LATEST
            )

        @app.middleware("http")
        async def monitor(request: Request, call_next):

            if request.url.path != route or request.method != "POST":
                return await call_next(request)

            start = time.perf_counter()
            status = 500

            self.in_flight.labels(route).inc()

            try:
                response = await call_next(request)
                status = response.status_code
                return response

            finally:
                duration = time.perf_counter() - start

                self.requests.labels(route, str(status)).inc()

                self.latency.labels(
                    route,
                    f"{status // 100}xx"
                ).observe(duration)

                self.in_flight.labels(route).dec()