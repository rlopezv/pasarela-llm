# SPDX-License-Identifier: EUPL-1.2
FROM python:3.12.12-slim
WORKDIR /app
COPY simulador.py .
RUN useradd -m -u 1001 simulador
USER 1001
ENV PUERTO=8000
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/salud')"
CMD ["python", "simulador.py"]
