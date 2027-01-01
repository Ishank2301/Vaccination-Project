FROM python:3.12-slim-bookworm AS builder
WORKDIR /src
COPY explorer/prepare.py explorer/prepare.py
COPY explorer/requirements.txt explorer/requirements.txt
COPY explorer/schema.json explorer/schema.json
COPY explorer/main.py explorer/main.py
COPY explorer/index.html explorer/index.html
COPY explorer/vercel.json explorer/vercel.json
COPY docs/Global_Vaccination_Analytics.ipynb docs/Global_Vaccination_Analytics.ipynb
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r explorer/requirements.txt uvicorn
RUN pip install beautifulsoup4 && python explorer/prepare.py /release


FROM python:3.12-slim-bookworm AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN --mount=type=bind,from=builder,source=/wheels,target=/wheels pip install --no-cache-dir --no-index /wheels/*.whl
COPY --from=builder /release/ ./

USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=4s --retries=15 CMD ["python","-c","from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/api/health',timeout=3).read()"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
