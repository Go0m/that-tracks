# Renovate keeps the digest current; the tag is for humans.
FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7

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

# Python as PID 1 ignores the default SIGTERM and would run until it is killed.
# On SIGINT the bot closes its Discord session and exits.
STOPSIGNAL SIGINT

CMD ["python", "bot.py"]
