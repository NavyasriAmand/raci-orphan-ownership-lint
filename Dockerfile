FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml Makefile README.md ./
COPY src ./src
COPY tests ./tests
COPY tools ./tools
COPY sql ./sql
COPY docs ./docs
ENV PYTHONPATH=src
CMD ["python3", "-m", "raci_orphan_ownership_lint.cli", "--allow-faults"]
