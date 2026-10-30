FROM python:3.12-slim
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt
 #All device scripts within the image; each service in the docker compose file has explicit commands for which scripts to run.
COPY *.py /app/
