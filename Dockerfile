FROM python:3.12-slim AS analysis
WORKDIR /study
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY data/areas.geojson data/
COPY templates/ templates/
COPY results/*.csv results/
COPY results/cuadricula.geojson results/
COPY tests/ tests/
RUN mkdir -p docs datos && python src/informe.py && python tests/check.py
CMD ["python", "src/informe.py"]

FROM nginxinc/nginx-unprivileged:stable-alpine AS web
COPY docs/ /usr/share/nginx/html/
EXPOSE 8080

