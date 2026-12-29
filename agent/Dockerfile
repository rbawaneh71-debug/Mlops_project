FROM python:3.12-slim
WORKDIR /srv
COPY agent/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY agent agent
COPY observability observability
USER 10001
EXPOSE 8002
CMD ["uvicorn", "agent.main:app", "--host", "0.0.0.0", "--port", "8002"]
