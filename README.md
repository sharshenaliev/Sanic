# Развертывание проекта


## Настройка окружения

Создайте `.env` файл заполните:

```shell
POSTGRES_DB=test
POSTGRES_USER=test
POSTGRES_PASSWORD=test
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=password

USER_EMAIL=user@example.com
USER_PASSWORD=string

SECRET_KEY=gfdmhghif38yrf9ew0jkf32
TOKEN_EXPIRATION=3600
```

## Сборка Docker образа

1. Запустите Docker Compose build:

    ```
    make build
    ```
   
2.  Запустите тесты:

    ```
    make test
    ```

4. При желании запустить без docker:

    ```
    python3 -m venv .venv
    ```
    Windows:
    ```
    .venv\Scripts\activate.bat
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser .venv\Scripts\Activate.ps1
    ```
    Linux / MacOs
    ```
    source .venv/bin/activate
    ```
   
    ```
    pip install -r requirements.txt
    pytest tests -vv
    sanic server
    ```

## Работа с API

Swagger UI 

`http://localhost:8000/docs/swagger`.

## To do 

- добавить миграции alembic
- добавить фильтрацию и пагинацию
- добавить пакентный менеджер uv
