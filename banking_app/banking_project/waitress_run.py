import os

from waitress import serve


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "banking_project.settings")
    from banking_project.wsgi import application

    serve(application, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
