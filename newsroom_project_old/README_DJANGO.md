# The Gazette — periódico en Django

## Estructura
- `newsroom/`: configuración y URLs del proyecto (aquí está `settings.py`).
- `accounts/`: perfiles y roles reader, writer y admin.
- `articles/`: artículos, editor, borradores y publicación.
- `templates/`: páginas HTML.
- `static/`: CSS, JavaScript e imágenes del template original.

## Instalar en Windows PowerShell
Abre PowerShell en la carpeta que contiene `manage.py` y ejecuta:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations accounts articles
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visita `http://127.0.0.1:8000/`. El administrador está en `/admin/`.

## Crear usuarios y asignar roles
En `/admin/`, crea usuarios desde Users. Al guardar se crea automáticamente su Profile con rol Lector. Luego abre Profiles y cambia el rol a `writer` o `admin` según corresponda. Un superusuario también puede entrar al panel de redacción.

## Flujo editorial
Los escritores crean artículos, los guardan como borradores y los publican desde `/redaccion/`. Solo los artículos publicados aparecen en la portada y pueden ser leídos por visitantes. Los escritores solo editan sus propios artículos; los administradores pueden gestionar todos.

## Antes de producción
Configura una `SECRET_KEY` segura, `DEBUG = False`, `ALLOWED_HOSTS`, HTTPS y almacenamiento persistente para `media/`. La base SQLite incluida es para desarrollo inicial.
