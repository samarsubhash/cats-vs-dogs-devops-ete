FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
ARG APP_VERSION=v3.0
ENV APP_VERSION=${APP_VERSION}
EXPOSE 8080
CMD ["python", "app.py"]
