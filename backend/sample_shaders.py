"""
Sample shaders for initial database seeding
"""

SAMPLE_SHADERS = [
    {
        "name": "Rainbow Gradient",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * 0.5;
    
    vec3 col = 0.5 + 0.5 * cos(t + uv.xyx + vec3(0, 2, 4));
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "gradient",
        "tags": ["gradient", "colorful", "simple"],
        "description": "A simple rainbow gradient that animates over time"
    },
    {
        "name": "Plasma Effect",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time;
    
    float v1 = sin(uv.x * 10.0 + t);
    float v2 = sin(uv.y * 10.0 + t * 1.3);
    float v3 = sin((uv.x + uv.y) * 10.0 + t * 0.7);
    
    float pattern = v1 + v2 + v3;
    
    vec3 col = vec3(
        sin(pattern + 0.0) * 0.5 + 0.5,
        sin(pattern + 2.0) * 0.5 + 0.5,
        sin(pattern + 4.0) * 0.5 + 0.5
    );
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "wave",
        "tags": ["plasma", "wave", "colorful"],
        "description": "Classic plasma effect with animated waves"
    },
    {
        "name": "Noise Field",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

float noise(vec2 st) {
    vec2 i = floor(st);
    vec2 f = fract(st);
    float a = random(i);
    float b = random(i + vec2(1.0, 0.0));
    float c = random(i + vec2(0.0, 1.0));
    float d = random(i + vec2(1.0, 1.0));
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(a, b, u.x) + (c - a)* u.y * (1.0 - u.x) + (d - b) * u.x * u.y;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * 0.2;
    
    float n = noise(uv * 5.0 + t);
    float n2 = noise(uv * 10.0 - t * 0.5);
    
    vec3 col = vec3(n, n * 0.5 + 0.3, 1.0 - n);
    col += n2 * 0.2;
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "noise",
        "tags": ["noise", "procedural", "blue"],
        "description": "Animated Perlin noise field"
    },
    {
        "name": "Mandelbrot Zoom",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

vec2 complexSqr(vec2 z) {
    return vec2(z.x * z.x - z.y * z.y, 2.0 * z.x * z.y);
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution) / min(u_resolution.x, u_resolution.y);
    float t = u_time * 0.1;
    
    vec2 c = uv * 2.5 - vec2(0.7, 0.0);
    c = c / (1.0 + t * 0.1) + vec2(-0.745, 0.113);
    
    vec2 z = vec2(0.0);
    float iter = 0.0;
    
    for (int i = 0; i < 100; i++) {
        if (dot(z, z) > 4.0) break;
        z = complexSqr(z) + c;
        iter++;
    }
    
    float smooth_iter = iter - log2(log2(dot(z, z))) + 4.0;
    
    vec3 col = vec3(0.0);
    col += vec3(0.1, 0.2, 0.4) * smoothstep(0.0, 20.0, smooth_iter);
    col += vec3(0.8, 0.6, 0.2) * smoothstep(20.0, 50.0, smooth_iter);
    col += vec3(0.9, 0.9, 1.0) * smoothstep(50.0, 100.0, smooth_iter);
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "fractal",
        "tags": ["fractal", "mandelbrot", "math"],
        "description": "Animated Mandelbrot set zoom"
    },
    {
        "name": "Raymarched Sphere",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float sdSphere(vec3 p, float r) {
    return length(p) - r;
}

float map(vec3 p) {
    float t = u_time;
    vec3 q = p;
    q.y += sin(t + p.x * 2.0) * 0.1;
    return sdSphere(q, 0.5);
}

vec3 getNormal(vec3 p) {
    vec2 e = vec2(0.001, 0.0);
    return normalize(vec3(
        map(p + e.xyy) - map(p - e.xyy),
        map(p + e.yxy) - map(p - e.yxy),
        map(p + e.yyx) - map(p - e.yyx)
    ));
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution) / min(u_resolution.x, u_resolution.y);
    
    vec3 ro = vec3(0.0, 0.0, 2.0);
    vec3 rd = normalize(vec3(uv, -1.0));
    
    float t = 0.0;
    for (int i = 0; i < 64; i++) {
        vec3 p = ro + rd * t;
        float d = map(p);
        if (d < 0.001 || t > 10.0) break;
        t += d;
    }
    
    vec3 col = vec3(0.05, 0.05, 0.1);
    if (t < 10.0) {
        vec3 p = ro + rd * t;
        vec3 n = getNormal(p);
        vec3 light = normalize(vec3(1.0, 1.0, 1.0));
        float diff = max(dot(n, light), 0.0);
        float spec = pow(max(dot(reflect(-light, n), -rd), 0.0), 32.0);
        
        col = vec3(0.8, 0.3, 0.2) * diff + vec3(1.0) * spec * 0.5;
    }
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "3d",
        "tags": ["3d", "raymarching", "sphere"],
        "description": "Raymarched sphere with lighting"
    },
    {
        "name": "Voronoi Pattern",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

vec2 random2(vec2 p) {
    return fract(sin(vec2(
        dot(p, vec2(127.1, 311.7)),
        dot(p, vec2(269.5, 183.3))
    )) * 43758.5453);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * 0.3;
    
    vec2 i_uv = floor(uv * 5.0);
    vec2 f_uv = fract(uv * 5.0);
    
    float min_dist = 1.0;
    
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            vec2 neighbor = vec2(float(x), float(y));
            vec2 point = random2(i_uv + neighbor);
            point = 0.5 + 0.5 * sin(t + 6.2831 * point);
            vec2 diff = neighbor + point - f_uv;
            float dist = length(diff);
            min_dist = min(min_dist, dist);
        }
    }
    
    vec3 col = vec3(min_dist);
    col = mix(vec3(0.2, 0.1, 0.4), vec3(0.8, 0.6, 0.9), min_dist);
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "geometric",
        "tags": ["voronoi", "geometric", "pattern"],
        "description": "Animated Voronoi diagram pattern"
    },
    {
        "name": "Particle System",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * 0.5;
    
    vec3 col = vec3(0.0);
    
    for (int i = 0; i < 30; i++) {
        float fi = float(i);
        vec2 pos = vec2(
            random(vec2(fi, 0.0)) + sin(t * random(vec2(fi, 1.0))) * 0.3,
            random(vec2(fi, 2.0)) + cos(t * random(vec2(fi, 3.0))) * 0.3
        );
        
        float d = length(uv - pos);
        float size = random(vec2(fi, 4.0)) * 0.03 + 0.01;
        float glow = exp(-d * d / (size * size));
        
        vec3 pcol = vec3(
            random(vec2(fi, 5.0)),
            random(vec2(fi, 6.0)),
            random(vec2(fi, 7.0))
        );
        col += pcol * glow;
    }
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "particles",
        "tags": ["particles", "glow", "colorful"],
        "description": "Animated particle system with glow"
    },
    {
        "name": "Domain Warping",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

float noise(vec2 st) {
    vec2 i = floor(st);
    vec2 f = fract(st);
    float a = random(i);
    float b = random(i + vec2(1.0, 0.0));
    float c = random(i + vec2(0.0, 1.0));
    float d = random(i + vec2(1.0, 1.0));
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(a, b, u.x) + (c - a)* u.y * (1.0 - u.x) + (d - b) * u.x * u.y;
}

vec2 warp(vec2 p, float t) {
    p.x += noise(p * 3.0 + t) * 0.5;
    p.y += noise(p * 3.0 + t + 100.0) * 0.5;
    return p;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * 0.2;
    
    vec2 warped = warp(uv * 3.0, t);
    float n = noise(warped * 2.0);
    
    vec3 col = mix(
        vec3(0.1, 0.4, 0.6),
        vec3(0.9, 0.7, 0.3),
        n
    );
    
    col += vec3(0.2, 0.1, 0.3) * noise(warped * 5.0 + t) * 0.3;
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "noise",
        "tags": ["noise", "domain-warping", "organic"],
        "description": "Domain warped noise for organic patterns"
    },
    {
        "name": "Sine Wave Interference",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time;
    
    float wave1 = sin(uv.x * 20.0 + t) * 0.5;
    float wave2 = sin(uv.y * 20.0 + t * 1.3) * 0.5;
    float wave3 = sin((uv.x + uv.y) * 15.0 + t * 0.7) * 0.5;
    
    float pattern = wave1 + wave2 + wave3;
    
    vec3 col = vec3(
        sin(pattern + 0.0) * 0.5 + 0.5,
        sin(pattern + 2.0) * 0.5 + 0.5,
        sin(pattern + 4.0) * 0.5 + 0.5
    );
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "wave",
        "tags": ["wave", "interference", "colorful"],
        "description": "Interfering sine waves creating patterns"
    },
    {
        "name": "Hexagonal Grid",
        "code": """precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

vec2 hexCoord(vec2 uv) {
    vec2 r = vec2(1.0, 1.732);
    vec2 h = r * 0.5;
    vec2 a = mod(uv, r) - h;
    vec2 b = mod(uv - h, r) - h;
    return dot(a, a) < dot(b, b) ? a : b;
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution) / min(u_resolution.x, u_resolution.y);
    float t = u_time * 0.5;
    
    vec2 hex = hexCoord(uv * 5.0);
    float dist = length(hex);
    
    float pattern = sin(dist * 3.0 - t) * 0.5 + 0.5;
    
    vec3 col = mix(
        vec3(0.1, 0.2, 0.3),
        vec3(0.6, 0.8, 1.0),
        pattern
    );
    
    col *= 1.0 - dist * 0.3;
    
    gl_FragColor = vec4(col, 1.0);
}""",
        "category": "geometric",
        "tags": ["hexagon", "geometric", "grid"],
        "description": "Animated hexagonal grid pattern"
    }
]

def seed_database(shaders_collection):
    """Seed the database with sample shaders"""
    from datetime import datetime
    
    for shader in SAMPLE_SHADERS:
        shader.update({
            "created_by": "system",
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "likes": 0,
            "views": 0
        })
        shaders_collection.insert_one(shader)
    
    print(f"✅ Seeded {len(SAMPLE_SHADERS)} sample shaders")

if __name__ == "__main__":
    from pymongo import MongoClient
    client = MongoClient("mongodb://localhost:27017")
    db = client.shader_ai_app
    seed_database(db.shaders)
