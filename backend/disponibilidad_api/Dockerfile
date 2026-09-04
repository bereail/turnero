FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY disponibilidad_api/requirements.txt disponibilidad_api/requirements.txt
RUN pip install --no-cache-dir --trusted-host pypi.org --trusted-host files.pythonhosted.org \
    -r disponibilidad_api/requirements.txt

# Solo lo que hace falta: la lógica pura de negocio (sin Django) y el servicio
# en sí. No se copia el resto del backend Django a propósito — este
# contenedor no lo necesita y no debería poder importarlo.
COPY negocio/__init__.py negocio/__init__.py
COPY negocio/logic negocio/logic
COPY disponibilidad_api disponibilidad_api

EXPOSE 8001

CMD ["uvicorn", "disponibilidad_api.main:app", "--host", "0.0.0.0", "--port", "8001"]
