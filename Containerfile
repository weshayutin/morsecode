FROM registry.access.redhat.com/ubi9/python-311:latest

USER 0

WORKDIR /opt/app-root/src

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir gunicorn==23.0.0

COPY . .

RUN chown -R 1001:0 /opt/app-root/src && \
    chmod -R g=u /opt/app-root/src && \
    mkdir -p /opt/app-root/data && \
    chown -R 1001:0 /opt/app-root/data && \
    chmod -R g=u /opt/app-root/data

USER 1001

ENV SECRET_KEY="change-me-in-production" \
    DATABASE_URL="sqlite:////opt/app-root/data/app.db" \
    FLASK_APP="run.py"

EXPOSE 8080

VOLUME ["/opt/app-root/data"]

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--access-logfile", "-", "run:app"]
