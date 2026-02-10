FROM python:3.8-slim


WORKDIR /src/

COPY . /src
COPY requirements.txt /src/requirements.txt

RUN pip install -r requirements.txt

EXPOSE 8000:8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# docker build -t fastapi .
# docker run -p 8000:8000 fastapi