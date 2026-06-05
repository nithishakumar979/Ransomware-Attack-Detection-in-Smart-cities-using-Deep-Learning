
FROM python:3.10-s
WORKDIR /app
RUN pip install fastapi uvicorn pydantic sqlalchemy websockets python-jose passlib bcrypt
COPY . /app
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]