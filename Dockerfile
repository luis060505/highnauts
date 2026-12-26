FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data COOKIE_SECURE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 10001 -m highnauts && mkdir /data && chown highnauts:highnauts /data
COPY --chown=highnauts:highnauts app.py spiel.py aktionen.py dienste.py woerter.py missionen.py ./
COPY --chown=highnauts:highnauts daten ./daten
COPY --chown=highnauts:highnauts static ./static
USER highnauts
EXPOSE 8000
# Genau ein Worker: Die Welt lebt im Speicher dieses Prozesses.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "16", "--timeout", "120", "app:app"]
