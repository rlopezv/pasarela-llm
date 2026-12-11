# SPDX-License-Identifier: EUPL-1.2
# Analizador de Presidio con modelo de spaCy en español y reconocedores propios.
FROM mcr.microsoft.com/presidio-analyzer:2.2.362

USER root
# Modelo de spaCy en español con versión fijada (compatible con spaCy 3.8 de la imagen base).
ARG MODELO_ES=https://github.com/explosion/spacy-models/releases/download/es_core_news_md-3.8.0/es_core_news_md-3.8.0-py3-none-any.whl
RUN pip install --no-cache-dir ${MODELO_ES}
COPY nlp.yaml analizador.yaml reconocedores.yaml /app/conf-es/
ENV NLP_CONF_FILE=/app/conf-es/nlp.yaml \
    ANALYZER_CONF_FILE=/app/conf-es/analizador.yaml \
    RECOGNIZER_REGISTRY_CONF_FILE=/app/conf-es/reconocedores.yaml
USER 1001
