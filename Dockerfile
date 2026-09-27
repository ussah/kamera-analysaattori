FROM python:3.11-slim

# Parameterisointi: build-argumentit ja niiden oletusarvot
ARG GEMINI_API_KEY=""
ARG IMAGE_DIR="/app/images"
ARG GEMINI_MODEL="gemini-2.5-flash"

# Asetetaan ympäristömuuttujat kontin käyttöön
ENV GEMINI_API_KEY=${GEMINI_API_KEY}
ENV IMAGE_DIR=${IMAGE_DIR}
ENV GEMINI_MODEL=${GEMINI_MODEL}

WORKDIR /app

# Asennetaan riippuvuudet
RUN pip install --no-cache-dir google-genai

# Kopioidaan skripti
COPY analyzer.py /app/analyzer.py

# Luodaan oletushakemisto kuville
RUN mkdir -p ${IMAGE_DIR}

# Suoritetaan analyysiskripti käynnistettäessä
CMD ["python", "/app/analyzer.py"]
