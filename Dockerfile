FROM python:3.14-slim
RUN useradd -u 1000 -m cios
WORKDIR /app
COPY --chown=cios:cios kernel.py client.py /app/
USER cios
VOLUME ["/wallet"]
CMD ["python", "-u", "client.py"]
