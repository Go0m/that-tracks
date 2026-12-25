# Renovate keeps the digest current; the tag is for humans.
FROM python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f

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
