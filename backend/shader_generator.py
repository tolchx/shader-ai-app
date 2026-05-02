"""
Advanced Shader Generator
Generates 450 unique GLSL shaders across multiple categories
"""

import random
import math
from datetime import datetime

# Color palettes
PALETTES = [
    ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"],
    ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe"],
    ["#43e97b", "#38f9d7", "#e0c3fc", "#8ec5fc", "#ffecd2"],
    ["#fa709a", "#fee140", "#30cfd0", "#330867", "#a8edea"],
    ["#ff9a9e", "#fecfef", "#feada6", "#f5efef", "#e6e9f0"],
    ["#13547a", "#80d0c7", "#ff6e7f", "#bfe9ff", "#e7f0fd"],
    ["#000000", "#434343", "#000428", "#004e92", "#1e3c72"],
    ["#ff00cc", "#333399", "#00ff87", "#60efff", "#0061ff"],
    ["#f83600", "#f9d423", "#ff4e50", "#f9d423", "#a8ff78"],
    ["#2af598", "#009efd", "#b490ca", "#5ee7df", "#66a6ff"],
]

# Shader templates
TEMPLATES = {
    "noise": """
precision highp float;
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

float fbm(vec2 st) {
    float value = 0.0;
    float amplitude = 0.5;
    for (int i = 0; i < 5; i++) {
        value += amplitude * noise(st);
        st *= 2.0;
        amplitude *= 0.5;
    }
    return value;
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * {speed};
    
    float n = fbm(uv * {scale} + t);
    float n2 = fbm(uv * {scale2} - t * 0.5);
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        n
    );
    col = mix(col, vec3({color3}), n2 * 0.5);
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "gradient": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * {speed};
    
    float angle = {angle} + t * 0.1;
    vec2 dir = vec2(cos(angle), sin(angle));
    float grad = dot(uv - 0.5, dir) + 0.5;
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        smoothstep(0.0, 1.0, grad + sin(t + uv.x * {wave}) * 0.1)
    );
    
    col = mix(col, vec3({color3}), sin(uv.y * {freq} + t) * 0.3);
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "geometric": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float sdBox(vec2 p, vec2 b) {
    vec2 d = abs(p) - b;
    return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}

float sdCircle(vec2 p, float r) {
    return length(p) - r;
}

float sdTriangle(vec2 p, float r) {
    float k = sqrt(3.0);
    p.x = abs(p.x) - r;
    p.y = p.y + r / k;
    if (p.x + k * p.y > 0.0) p = vec2(p.x - k * p.y, -k * p.x - p.y) / 2.0;
    p.x -= clamp(p.x, -2.0 * r, 0.0);
    return -length(p) * sign(p.y);
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution) / min(u_resolution.x, u_resolution.y);
    float t = u_time * {speed};
    
    float d = 1e9;
    
    {shape_code}
    
    vec3 col = vec3(0.0);
    float fill = smoothstep(0.01, -0.01, d);
    col = mix(vec3({color1}), vec3({color2}), fill);
    col += vec3({color3}) * smoothstep(0.05, 0.0, abs(d));
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "fractal": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

vec2 complexMul(vec2 a, vec2 b) {
    return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x);
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_resolution) / min(u_resolution.x, u_resolution.y);
    float t = u_time * {speed};
    
    vec2 z = uv * {zoom};
    vec2 c = vec2({cx}, {cy});
    
    float iter = 0.0;
    for (int i = 0; i < 100; i++) {
        if (dot(z, z) > 4.0) break;
        z = complexMul(z, z) + c;
        iter++;
    }
    
    float smooth_iter = iter - log2(log2(dot(z, z))) + 4.0;
    vec3 col = vec3(0.0);
    
    col += vec3({color1}) * smoothstep(0.0, 20.0, smooth_iter);
    col += vec3({color2}) * smoothstep(20.0, 50.0, smooth_iter);
    col += vec3({color3}) * smoothstep(50.0, 100.0, smooth_iter);
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "wave": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * {speed};
    
    float wave1 = sin(uv.x * {freq1} + t) * {amp1};
    float wave2 = sin(uv.y * {freq2} + t * 1.3) * {amp2};
    float wave3 = sin((uv.x + uv.y) * {freq3} + t * 0.7) * {amp3};
    
    float pattern = wave1 + wave2 + wave3;
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        smoothstep(-1.0, 1.0, pattern)
    );
    
    col += vec3({color3}) * abs(pattern) * 0.5;
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "particles": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * {speed};
    
    vec3 col = vec3(0.0);
    
    for (int i = 0; i < 20; i++) {
        float fi = float(i);
        vec2 pos = vec2(
            random(vec2(fi, 0.0)) + sin(t * random(vec2(fi, 1.0))) * 0.3,
            random(vec2(fi, 2.0)) + cos(t * random(vec2(fi, 3.0))) * 0.3
        );
        
        float d = length(uv - pos);
        float size = random(vec2(fi, 4.0)) * 0.05 + 0.01;
        float glow = exp(-d * d / (size * size));
        
        vec3 pcol = mix(vec3({color1}), vec3({color2}), random(vec2(fi, 5.0)));
        col += pcol * glow * random(vec2(fi, 6.0));
    }
    
    col = mix(vec3({color3}) * 0.1, col, min(col.x + col.y + col.z, 1.0));
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "raymarching": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float sdSphere(vec3 p, float r) {
    return length(p) - r;
}

float sdBox(vec3 p, vec3 b) {
    vec3 d = abs(p) - b;
    return length(max(d, 0.0)) + min(max(d.x, max(d.y, d.z)), 0.0);
}

float map(vec3 p) {
    float t = u_time * {speed};
    vec3 q = p;
    q.y += sin(t + p.x * 2.0) * 0.2;
    q.z += cos(t + p.y * 2.0) * 0.2;
    
    float sphere = sdSphere(q, 0.5);
    float box = sdBox(p, vec3(0.3));
    
    return {op}(sphere, box);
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
    
    vec3 col = vec3({color3});
    if (t < 10.0) {
        vec3 p = ro + rd * t;
        vec3 n = getNormal(p);
        vec3 light = normalize(vec3(1.0, 1.0, 1.0));
        float diff = max(dot(n, light), 0.0);
        float spec = pow(max(dot(reflect(-light, n), -rd), 0.0), 32.0);
        
        col = mix(vec3({color1}), vec3({color2}), diff);
        col += vec3(1.0) * spec * 0.5;
    }
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "domain_warping": """
precision highp float;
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
    float t = u_time * {speed};
    
    vec2 warped = warp(uv * {scale}, t);
    float n = noise(warped * 2.0);
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        n
    );
    
    col += vec3({color3}) * noise(warped * 5.0 + t) * 0.3;
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "reaction_diffusion": """
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    float t = u_time * {speed};
    
    float pattern = 0.0;
    for (float i = 1.0; i < 5.0; i++) {
        float fi = i * 2.0;
        pattern += sin(uv.x * fi + t * i * 0.3) * cos(uv.y * fi + t * i * 0.2) / fi;
    }
    
    pattern = smoothstep(-0.5, 0.5, pattern);
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        pattern
    );
    
    col += vec3({color3}) * sin(pattern * 10.0 + t) * 0.1;
    
    gl_FragColor = vec4(col, 1.0);
}
""",
    "voronoi": """
precision highp float;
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
    float t = u_time * {speed};
    
    vec2 i_uv = floor(uv * {scale});
    vec2 f_uv = fract(uv * {scale});
    
    float min_dist = 1.0;
    vec2 min_point;
    
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            vec2 neighbor = vec2(float(x), float(y));
            vec2 point = random2(i_uv + neighbor);
            point = 0.5 + 0.5 * sin(t + 6.2831 * point);
            vec2 diff = neighbor + point - f_uv;
            float dist = length(diff);
            if (dist < min_dist) {
                min_dist = dist;
                min_point = point;
            }
        }
    }
    
    vec3 col = mix(
        vec3({color1}),
        vec3({color2}),
        min_dist
    );
    
    col += vec3({color3}) * (1.0 - min_dist);
    
    gl_FragColor = vec4(col, 1.0);
}
"""
}

SHAPE_CODES = {
    "box": """
    for (int i = 0; i < 5; i++) {
        float fi = float(i);
        vec2 pos = vec2(sin(t + fi) * 0.3, cos(t + fi * 1.3) * 0.3);
        d = min(d, sdBox(uv - pos, vec2(0.1 + fi * 0.02)));
    }
""",
    "circle": """
    for (int i = 0; i < 5; i++) {
        float fi = float(i);
        vec2 pos = vec2(sin(t + fi) * 0.3, cos(t + fi * 1.3) * 0.3);
        d = min(d, sdCircle(uv - pos, 0.1 + fi * 0.02));
    }
""",
    "triangle": """
    for (int i = 0; i < 5; i++) {
        float fi = float(i);
        vec2 pos = vec2(sin(t + fi) * 0.3, cos(t + fi * 1.3) * 0.3);
        d = min(d, sdTriangle(uv - pos, 0.1 + fi * 0.02));
    }
""",
    "mixed": """
    d = min(d, sdBox(uv, vec2(0.2)));
    d = min(d, sdCircle(uv - vec2(sin(t) * 0.3, 0.0), 0.1));
    d = min(d, sdTriangle(uv - vec2(0.0, cos(t) * 0.3), 0.1));
"""
}

OPS = ["min", "max", "mix"]

def hex_to_vec3(hex_color):
    """Convert hex color to vec3 string"""
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0
    return f"{r:.3f}, {g:.3f}, {b:.3f}"

def generate_shader(index: int, category: str = "generated") -> dict:
    """Generate a unique shader"""
    template_name = random.choice(list(TEMPLATES.keys()))
    template = TEMPLATES[template_name]
    palette = random.choice(PALETTES)
    
    params = {
        "speed": round(random.uniform(0.1, 1.0), 2),
        "scale": round(random.uniform(1.0, 10.0), 1),
        "scale2": round(random.uniform(1.0, 10.0), 1),
        "color1": hex_to_vec3(palette[0]),
        "color2": hex_to_vec3(palette[1]),
        "color3": hex_to_vec3(palette[2]),
        "angle": round(random.uniform(0, 3.14159), 2),
        "wave": round(random.uniform(1.0, 5.0), 1),
        "freq": round(random.uniform(1.0, 10.0), 1),
        "freq1": round(random.uniform(5.0, 20.0), 1),
        "freq2": round(random.uniform(5.0, 20.0), 1),
        "freq3": round(random.uniform(5.0, 20.0), 1),
        "amp1": round(random.uniform(0.1, 0.5), 2),
        "amp2": round(random.uniform(0.1, 0.5), 2),
        "amp3": round(random.uniform(0.1, 0.5), 2),
        "cx": round(random.uniform(-0.8, 0.8), 2),
        "cy": round(random.uniform(-0.8, 0.8), 2),
        "zoom": round(random.uniform(1.0, 3.0), 1),
        "shape_code": random.choice(list(SHAPE_CODES.values())),
        "op": random.choice(OPS),
    }
    
    code = template.format(**params)
    
    return {
        "name": f"{template_name.title()} #{index}",
        "code": code,
        "category": category,
        "tags": [template_name, "generated", "auto", f"palette-{random.randint(1, 10)}"],
        "description": f"Auto-generated {template_name} shader with {palette[0]}-{palette[1]}-{palette[2]} palette",
        "created_by": "system",
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "likes": 0,
        "views": 0
    }

def generate_batch(count: int = 450) -> list:
    """Generate a batch of shaders"""
    return [generate_shader(i) for i in range(count)]

if __name__ == "__main__":
    # Test generation
    shader = generate_shader(0)
    print(f"Generated: {shader['name']}")
    print(f"Category: {shader['category']}")
    print(f"Tags: {shader['tags']}")
    print("\nCode preview:")
    print(shader['code'][:200] + "...")
