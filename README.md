# Gestión de tareas

API backend hecha con FastAPI para llevar una lista de tareas. Cada tarea tiene título, contenido y fecha de vencimiento. Los datos se guardan en SQLite.

La lógica no está metida en los endpoints. Hay una clase `NoteManager` que se encarga de crear la tarea, limpiar el contenido, marcarla como hecha y consultar las que ya han caducado. El acceso a la base de datos va aparte, detrás de un repositorio (Implementación del patrón repository), así el servicio no depende de cómo se persiste.

## Arrancar la API

Desde la carpeta `fastapi-notes`:

```bash
uvicorn api.main:app --reload
```

Queda en `http://127.0.0.1:8000`. La documentación interactiva está en `http://127.0.0.1:8000/docs`.

Al arrancar se crea `notes.db` si todavía no existe.

## Endpoints

Las fechas van en formato ISO, por ejemplo `2026-12-31T18:00:00`.

### Crear una tarea

`POST /notes` — **201**

```json
{
  "title": "Entregar práctica",
  "content": "Revisar los endpoints antes de subirla",
  "deadline": "2026-12-31T18:00:00"
}
```

El título tiene que tener al menos 2 caracteres y el contenido al menos 3. Si el cuerpo no cumple eso, FastAPI responde **422**.

`NoteManager` sustituye algunas palabras del contenido (`spam`, `phishing`, `malware`, `fraude`, `estafa`) por asteriscos antes de guardarlo.

### Obtener una tarea

`GET /notes/{id}` — **200**

Devuelve la tarea con su `id`, `is_done` y `created_at`. Si ese id no existe, responde **404**.

### Marcar una tarea como completada

`PATCH /notes/{id}` — **200**

```json
{
  "is_done": true
}
```

Actualiza el estado. Si la tarea no existe, **404**. Si falta `is_done` o no es un booleano, **422**.

Se usa PATCH porque solo cambia un campo de un recurso que ya existe. DELETE, más abajo, borra la tarea entera.

### Tareas caducadas

`GET /notes/expired` — **200**

Lista las tareas cuya fecha de vencimiento ya ha pasado. Cada elemento trae `id` y `title`. Si no hay ninguna, la lista llega vacía.

### Borrar una tarea

`DELETE /notes/{id}` — **204**

No devuelve cuerpo. Si el id no existe, **404**.

## Pruebas

Con la API en marcha, desde `project-2`:

```bash
python test_python.py
```

El script usa `requests` contra `localhost`. Comprueba el código HTTP y, en los GET, también el cuerpo. Incluye peticiones con datos incorrectos para ver que la API responde 404 o 422.

## Estructura

```
project-2/
├── api/
│   ├── main.py        # endpoints
│   ├── schemas.py     # modelos Pydantic
│   ├── models.py      # tabla notes
│   ├── services.py    # NoteManager y repositorio
│   └── database.py    # conexión SQLite
├── test_python.py
└── README.md
```
