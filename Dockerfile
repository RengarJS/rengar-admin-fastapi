FROM docker.1ms.run/library/python:3.13-slim

# 设置工作目录
WORKDIR /code

COPY ./requirements.txt /code/requirements.txt

RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

COPY . /code

# 暴露端口
EXPOSE 8000

# 设置生产环境变量
ENV env=prod

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]