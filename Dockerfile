# 1단계: Tailwind CSS 빌드
FROM node:22-alpine AS css
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci
COPY static/src ./static/src
COPY templates ./templates
COPY apps ./apps
RUN npx @tailwindcss/cli -i static/src/main.css -o static/css/site.css --minify

# 2단계: Django 앱
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 1000 app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=app:app . .
COPY --from=css --chown=app:app /build/static/css/site.css static/css/site.css
RUN mkdir -p /app/data /app/media /app/staticfiles && chown -R app:app /app
USER app
EXPOSE 8000
ENTRYPOINT ["./deploy/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
