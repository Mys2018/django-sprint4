# Блогикум. Часть 3

Блог на Django с регистрацией, открытыми профилями, публикациями с
изображениями и комментариями. В ленте, профиле и категории отображается до
10 публикаций на страницу. Автор видит свои скрытые и отложенные публикации
в профиле и по прямой ссылке.

## Локальный запуск

Выполните команды из корня проекта в виртуальном окружении Python 3.12.

```shell
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py runserver
```

Сайт доступен по адресу `http://127.0.0.1:8000/`. Для заполнения пустой базы
учебными публикациями выполните `python blogicum/manage.py loaddata db.json`.
Для доступа к админке по адресу `/admin/` создайте администратора командой
`python blogicum/manage.py createsuperuser`.

Письма для восстановления пароля сохраняются в `blogicum/sent_emails/`.
Загруженные изображения хранятся в `blogicum/media/`.

## Проверка

```shell
python -m pytest
python -m flake8 blogicum
```

Тесты и шаблоны взяты из [прекода Яндекс Практикума](https://github.com/yandex-praktikum/django_sprint4).
