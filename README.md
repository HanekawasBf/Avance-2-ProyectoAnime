# AnimeCatálogo

Una página web para explorar animes, guardar tus favoritos y escribir reseñas.

---

## ¿Qué se puede hacer?

**Sin cuenta**
- Ver el catálogo de animes organizado por género y la sección **Mejor calificados**.
- Buscar por nombre y filtrar por género o estado (finalizado / en emisión).
- Abrir la página de cada anime: sinopsis, año, episodios, estudio, galería de imágenes, tráiler, animes parecidos y las reseñas de otras personas.
- Marcar favoritos con el corazón. Sin cuenta se guardan solo en tu navegador.
- Cambiar entre tema claro y oscuro.

**Con cuenta**
- Crear una cuenta e iniciar sesión.
- Tus favoritos se guardan en tu cuenta, así que los ves igual desde cualquier navegador.
- Escribir reseñas con calificación del 1 al 10. Tu reseña aparece con tu nombre de usuario.

---

1. **React** dibuja las pantallas y los botones.
2. Cuando necesita datos (la lista de animes, tus favoritos), se los pide a **Django**.
3. **Django** revisa que todo esté bien (por ejemplo, que la calificación sea de 1 a 10) y guarda o entrega la información desde la **base de datos**.

### ¿Cómo funciona el inicio de sesión?

- Al registrarte o iniciar sesión, Django te entrega una especie de **"pase"** (un *token*).
- El navegador lo guarda y lo manda en cada petición que lo necesita (favoritos y publicar reseñas). Así Django sabe quién eres sin pedirte la contraseña a cada rato.
- Las contraseñas **no se guardan tal cual**: Django las guarda cifradas.
- Al presionar **Salir**, el navegador olvida el pase.
- Ver el catálogo y leer reseñas es público: no hace falta cuenta.

---

## ¿Qué hay en cada carpeta?

| Carpeta o archivo | Para qué sirve |
|---|---|
| `catalogo/` | Los animes, géneros, imágenes y favoritos; también el registro y el login |
| `resenas/` | Las reseñas |
| `config/` | La configuración general de Django |
| `frontend/` | La parte visual (React): páginas, botones, estilos |
| `animes.json` | Los datos iniciales: 87 animes listos para cargar |
| `db.sqlite3` | La base de datos (se crea sola al preparar el proyecto) |

Dentro de `frontend/src/` las páginas están en `pages/` (Inicio, Detalle de anime, Favoritos, Login)
y las piezas reutilizables, como la tarjeta de anime o la barra superior, en `components/`.

---

## Cómo ponerlo a funcionar

Necesitas tener instalados **Python** y **Node.js**. Se usan **dos terminales**: una para Django y otra para React.

### Terminal 1: Django (Windows PowerShell)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py cargar_animes
python manage.py createsuperuser
python manage.py runserver
```

### Terminal 2: React

```bash
cd frontend
npm install
npm run dev
```

Abre **http://localhost:5173** en tu navegador y listo.

> Las dos terminales deben quedar abiertas mientras uses la página.

---


**Datos que guarda la base de datos:** animes, géneros, imágenes de cada anime, reseñas
(con calificación de 1 a 10 y el autor), usuarios y favoritos (cada usuario puede marcar un anime una sola vez).
