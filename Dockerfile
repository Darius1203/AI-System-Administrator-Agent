FROM ollama/ollama:latest AS custom_ollama

RUN apt-get update && apt-get install -y curl

RUN echo '#!/bin/bash' > /usr/local/bin/ollama_init.sh && \
    echo '/bin/ollama serve &' >> /usr/local/bin/ollama_init.sh && \
    echo 'OLLAMA_PID=$!' >> /usr/local/bin/ollama_init.sh && \
    echo 'echo "Asteptam pornirea serverului Ollama..."' >> /usr/local/bin/ollama_init.sh && \
    echo 'while ! curl -s http://localhost:11434/api/tags > /dev/null; do' >> /usr/local/bin/ollama_init.sh && \
    echo '    sleep 2' >> /usr/local/bin/ollama_init.sh && \
    echo 'done' >> /usr/local/bin/ollama_init.sh && \
    echo 'echo "Server pornit. Verificam modelul..."' >> /usr/local/bin/ollama_init.sh && \
    echo '/bin/ollama pull llama3.2:3b' >> /usr/local/bin/ollama_init.sh && \
    echo 'wait $OLLAMA_PID' >> /usr/local/bin/ollama_init.sh

RUN chmod +x /usr/local/bin/ollama_init.sh

FROM python:3.11-slim AS mcp_server_builder
WORKDIR /app
COPY mcp_server.py .
COPY Folder_test /app/Folder_test

RUN pip install --no-cache-dir --default-timeout=100 --upgrade pip && \
    pip install --no-cache-dir --default-timeout=100 fastmcp uvicorn mcp>=1.0.0

EXPOSE 8100
CMD ["python", "mcp_server.py"]

FROM python:3.11-slim AS adk_agent_builder
WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip setuptools wheel

RUN pip install --no-cache-dir --default-timeout=100 "pydantic>=2.0"
RUN pip install --no-cache-dir --default-timeout=100 litellm
RUN pip install --no-cache-dir --default-timeout=100 google-adk

RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

COPY mcp_server.py .
COPY manual_test.py .
COPY Folder_test /app/Folder_test

RUN mkdir sysadmin_agent
COPY agent.py sysadmin_agent/
COPY __init__.py sysadmin_agent/

ENV PATH="/usr/local/bin:/usr/local/sbin:/usr/bin:/sbin:/bin:/root/.local/bin"
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["adk", "web", ".", "--host", "0.0.0.0", "--port", "8000"]