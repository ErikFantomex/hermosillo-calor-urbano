FROM python:3.12-slim AS analysis
WORKDIR /study
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY data/areas.geojson data/
COPY data/sitios_bio.geojson data/
COPY templates/ templates/
COPY results/*.csv results/
COPY results/cuadricula.geojson results/
COPY results/bio_mapa.json results/bio_cuadricula.geojson results/
COPY tests/ tests/
RUN mkdir -p docs datos && python src/informe.py && python src/bio_informe.py && python tests/check.py && python tests/check_bio.py
CMD ["sh", "-c", "python src/informe.py && python src/bio_informe.py"]

FROM nginxinc/nginx-unprivileged:stable-alpine AS web
COPY docs/ /usr/share/nginx/html/
EXPOSE 8080

