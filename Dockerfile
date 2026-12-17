FROM docker.1ms.run/library/python:3.13-slim

WORKDIR /code
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple uv==0.13.10
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --default-index https://pypi.tuna.tsinghua.edu.cn/simple
COPY . /code
ENV PATH="/code/.venv/bin:$PATH" env=prod
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
