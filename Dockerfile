FROM python:3.12-slim

WORKDIR /app
COPY scripts/ ./scripts/
COPY references/ ./references/

RUN pip install --no-cache-dir pyyaml

VOLUME ["/app/output"]
ENV TZ=Asia/Shanghai

CMD ["python", "scripts/trending.py", "--ai-first", "--recommend", "--template", "card", "--save", "/app/output/trending.txt"]
