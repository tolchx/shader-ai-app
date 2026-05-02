# Shader AI App - API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Currently no authentication required (development mode).

## Endpoints

### Health Check
```http
GET /
```

**Response:**
```json
{
  "message": "Shader AI App API",
  "version": "1.0.0"
}
```

---

### Shaders

#### List Shaders
```http
GET /api/shaders?category={category}&tag={tag}&limit={limit}
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| category | string | - | Filter by category |
| tag | string | - | Filter by tag |
| limit | int | 50 | Maximum results |

**Response:**
```json
[
  {
    "_id": "string",
    "name": "string",
    "code": "string",
    "category": "string",
    "tags": ["string"],
    "description": "string",
    "created_by": "string",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00",
    "likes": 0,
    "views": 0
  }
]
```

#### Get Shader
```http
GET /api/shaders/{shader_id}
```

**Response:**
```json
{
  "_id": "string",
  "name": "string",
  "code": "string",
  "category": "string",
  "tags": ["string"],
  "description": "string",
  "created_by": "string",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00",
  "likes": 0,
  "views": 0
}
```

#### Create Shader
```http
POST /api/shaders
Content-Type: application/json
```

**Request Body:**
```json
{
  "name": "My Shader",
  "code": "precision highp float;\n...",
  "category": "custom",
  "tags": ["tag1", "tag2"],
  "description": "Description"
}
```

**Response:**
```json
{
  "_id": "string",
  "name": "My Shader",
  "code": "...",
  "category": "custom",
  "tags": ["tag1", "tag2"],
  "description": "Description",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00",
  "likes": 0,
  "views": 0
}
```

#### Update Shader
```http
PUT /api/shaders/{shader_id}
Content-Type: application/json
```

**Request Body:** Same as Create

**Response:** Updated shader object

#### Delete Shader
```http
DELETE /api/shaders/{shader_id}
```

**Response:**
```json
{
  "message": "Shader deleted"
}
```

#### Like Shader
```http
POST /api/shaders/{shader_id}/like
```

**Response:**
```json
{
  "likes": 1
}
```

---

### Images

#### Upload Image
```http
POST /api/upload
Content-Type: multipart/form-data
```

**Request Body:**
| Field | Type | Description |
|-------|------|-------------|
| file | File | Image file (PNG, JPG, GIF, WebP) |

**Response:**
```json
{
  "image_id": "string",
  "path": "uploads/string.png"
}
```

#### Analyze Image
```http
POST /api/analyze-image/{image_id}
```

**Response:**
```json
{
  "image_id": "string",
  "analysis": {
    "colors": ["#FF6B6B", "#4ECDC4", "#45B7D1"],
    "patterns": ["geometric", "gradient"],
    "mood": "energetic",
    "complexity": "medium",
    "description": "Vibrant geometric pattern"
  },
  "generated_shader": "precision highp float;\n..."
}
```

---

### Generation

#### Generate Shaders Batch
```http
POST /api/generate-shaders
Content-Type: application/json
```

**Request Body:**
```json
{
  "count": 10,
  "category": "generated"
}
```

**Response:**
```json
{
  "generated": 10,
  "shaders": [
    {
      "_id": "string",
      "name": "Noise #0",
      "code": "...",
      "category": "generated",
      "tags": ["noise", "generated", "auto"],
      "description": "Auto-generated noise shader"
    }
  ]
}
```

---

## WebSocket Events

### Connection
```javascript
const socket = io('http://localhost:8000');
```

### Client → Server Events

#### Join Room
```javascript
socket.emit('join_room', 'room_name');
```

#### Leave Room
```javascript
socket.emit('leave_room', 'room_name');
```

#### Share Shader Preview
```javascript
socket.emit('shader_preview', {
  code: "shader code...",
  timestamp: Date.now()
});
```

#### Send Cursor Position
```javascript
socket.emit('cursor_move', {
  x: 100,
  y: 200
});
```

#### Send Chat Message
```javascript
socket.emit('chat_message', {
  text: "Hello!",
  user: "Username"
});
```

### Server → Client Events

#### Connected
```javascript
socket.on('connected', (data) => {
  console.log('Connected with SID:', data.sid);
});
```

#### Shader Created
```javascript
socket.on('shader_created', (shader) => {
  console.log('New shader:', shader.name);
});
```

#### Shader Updated
```javascript
socket.on('shader_updated', (shader) => {
  console.log('Updated shader:', shader.name);
});
```

#### Shader Deleted
```javascript
socket.on('shader_deleted', (data) => {
  console.log('Deleted shader:', data.id);
});
```

#### Shader Preview Update
```javascript
socket.on('shader_preview_update', (data) => {
  console.log('Preview update from:', data.sid);
});
```

#### Cursor Update
```javascript
socket.on('cursor_update', (data) => {
  console.log('Cursor from', data.sid, ':', data.x, data.y);
});
```

#### Chat Message
```javascript
socket.on('chat_message', (data) => {
  console.log(data.user + ':', data.text);
});
```

#### Batch Generated
```javascript
socket.on('shaders_batch_generated', (data) => {
  console.log('Generated', data.count, 'shaders');
});
```

---

## Error Responses

### 404 Not Found
```json
{
  "error": "Shader not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

---

## Rate Limits

- **API requests**: 100 per minute
- **WebSocket messages**: 1000 per minute
- **Batch generation**: Maximum 100 shaders per request

---

## Examples

### cURL Examples

#### Create Shader
```bash
curl -X POST http://localhost:8000/api/shaders \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Shader",
    "code": "precision highp float; uniform float u_time; void main() { gl_FragColor = vec4(1.0); }",
    "category": "test",
    "tags": ["test"]
  }'
```

#### Upload Image
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@image.png"
```

#### Generate Batch
```bash
curl -X POST http://localhost:8000/api/generate-shaders \
  -H "Content-Type: application/json" \
  -d '{"count": 10, "category": "test"}'
```

### JavaScript Examples

#### Fetch Shaders
```javascript
const response = await fetch('http://localhost:8000/api/shaders?limit=10');
const shaders = await response.json();
```

#### Create Shader
```javascript
const response = await fetch('http://localhost:8000/api/shaders', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'My Shader',
    code: 'precision highp float;...',
    category: 'custom',
    tags: ['tag1']
  })
});
const shader = await response.json();
```
