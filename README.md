# Shader AI App 🎨✨

Una aplicación web completa para crear, editar, compartir y generar shaders GLSL con análisis de imágenes por IA y colaboración en tiempo real.

## 🎯 Características

- **📝 Editor de Shaders**: Editor Ace con sintaxis GLSL, autocompletado y temas
- **🎥 Preview en Tiempo Real**: Renderizado WebGL con seguimiento de mouse
- **🖼️ Análisis de Imágenes**: Sube una imagen y la IA genera un shader basado en ella
- **🤖 Generación Masiva**: Genera 450 shaders automáticamente vía API
- **👥 Colaboración en Tiempo Real**: WebSockets para edición simultánea
- **📚 Biblioteca de Shaders**: Guarda, organiza y busca shaders
- **💬 Chat Integrado**: Comunicación entre usuarios conectados
- **🌐 API REST**: Endpoints completos para CRUD de shaders

## 🚀 Inicio Rápido

### 1. Instalar Dependencias

```bash
cd shader-ai-app
uv pip install -r backend/requirements.txt
```

### 2. Iniciar MongoDB (si no está corriendo)

```bash
mkdir -p data/db
mongod --dbpath data/db
```

### 3. Iniciar la Aplicación

```bash
./start.sh
```

O manualmente:

```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend
cd frontend
python -m http.server 3000
```

### 4. Abrir en Navegador

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

## 📁 Estructura del Proyecto

```
shader-ai-app/
├── backend/
│   ├── main.py              # API FastAPI + WebSockets
│   └── requirements.txt     # Dependencias Python
├── frontend/
│   ├── index.html           # Interfaz principal
│   └── app.js               # Lógica del frontend
├── .env                     # Variables de entorno
├── start.sh                 # Script de inicio
└── README.md                # Este archivo
```

## 🔧 API Endpoints

### Shaders
- `GET /api/shaders` - Listar shaders (con filtros)
- `GET /api/shaders/{id}` - Obtener shader
- `POST /api/shaders` - Crear shader
- `PUT /api/shaders/{id}` - Actualizar shader
- `DELETE /api/shaders/{id}` - Eliminar shader
- `POST /api/shaders/{id}/like` - Dar like

### Imágenes
- `POST /api/upload` - Subir imagen
- `POST /api/analyze-image/{id}` - Analizar imagen con IA

### Generación
- `POST /api/generate-shaders` - Generar shaders en batch

### WebSocket Events
- `connect` / `disconnect`
- `shader_preview` - Compartir preview
- `cursor_move` - Seguimiento de cursor
- `chat_message` - Mensajes de chat
- `join_room` / `leave_room` - Salas

## 🎨 Uso del Editor

### Atajos de Teclado
- `Ctrl+Enter` - Compilar shader
- `Ctrl+S` - Guardar shader

### Uniforms Disponibles
```glsl
uniform float u_time;       // Tiempo en segundos
uniform vec2 u_resolution;  // Tamaño del canvas
uniform vec2 u_mouse;       // Posición del mouse
```

### Ejemplo de Shader
```glsl
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec3 col = 0.5 + 0.5 * cos(u_time + uv.xyx + vec3(0, 2, 4));
    gl_FragColor = vec4(col, 1.0);
}
```

## 🖼️ Análisis de Imágenes

1. Haz clic en "Upload Image" o arrastra una imagen
2. La IA analiza colores, patrones y mood
3. Se genera automáticamente un shader basado en el análisis
4. ¡Edita y guarda el resultado!

## 🤖 Generación Automática

Haz clic en "Generate 450" para crear automáticamente 450 shaders variados:
- Ruido (Noise)
- Gradientes
- Geométricos
- Fractales
- Ondas (Waves)
- Partículas

## 👥 Colaboración

- Abre la misma URL en múltiples navegadores
- Los cambios se sincronizan en tiempo real
- Chat integrado para comunicación
- Seguimiento de cursores en tiempo real

## 🔧 Configuración

Edita `.env` para configurar:

```env
MONGO_URI=mongodb://localhost:27017
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:3000
```

## 📚 Stack Tecnológico

- **Backend**: FastAPI, Socket.IO, MongoDB, Pillow
- **Frontend**: Vanilla JS, Ace Editor, WebGL, Tailwind CSS
- **Tiempo Real**: WebSockets (Socket.IO)
- **Base de Datos**: MongoDB

## 🚀 Próximos Pasos

- [ ] Integrar OpenAI/Claude para análisis real de imágenes
- [ ] Exportar a vídeo (MP4/GIF)
- [ ] Shader gallery pública
- [ ] Sistema de usuarios y autenticación
- [ ] Fork/branch de shaders
- [ ] Comentarios en shaders

## 📝 Licencia

MIT - ¡Usa, modifica y comparte!
