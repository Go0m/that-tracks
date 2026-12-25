# Renovate keeps the digest current; the tag is for humans.
FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a

WORKDIR /app

COPY requirements.txt .
# Wheels only, so no package's build script runs. Nothing installs at runtime,
# so pip goes once the requirements are in.
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements.txt \
    && pip uninstall --yes pip

COPY bot.py links.py watchdog.py ./

RUN useradd --system --uid 10001 --no-create-home bot
# Numeric, so Kubernetes' runAsNonRoot can check it.
USER 10001

ENV PYTHONUNBUFFERED=1

CMD ["python", "bot.py"]
