FROM python:3.12-slim
WORKDIR /app
COPY src ./src
COPY data ./data
ENV PYTHONPATH=/app/src JOBTRACKER_DB=/data/jobtracker.db
RUN mkdir -p /data && useradd --create-home appuser && chown -R appuser /data /app
USER appuser
EXPOSE 8765
CMD ["python3", "-m", "jobtracker", "serve", "--host", "0.0.0.0", "--port", "8765"]
