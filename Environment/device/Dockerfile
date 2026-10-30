FROM python:3.12-slim
RUN pip install --no-cache-dir paho-mqtt=2.1.0
 #All device scripts within the image; each service in the docker compose file has explicit commands for which scripts to run.
 COPY *.py /app/
 