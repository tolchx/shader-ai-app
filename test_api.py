"""
Test script for Shader AI App API
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_root():
    """Test root endpoint"""
    response = requests.get(f"{BASE_URL}/")
    print(f"Root: {response.json()}")
    assert response.status_code == 200

def test_create_shader():
    """Test creating a shader"""
    shader = {
        "name": "Test Shader",
        "code": "precision highp float;\nuniform float u_time;\nvoid main() { gl_FragColor = vec4(1.0); }",
        "category": "test",
        "tags": ["test", "simple"],
        "description": "A simple test shader"
    }
    response = requests.post(f"{BASE_URL}/api/shaders", json=shader)
    print(f"Create: {response.json()}")
    assert response.status_code == 200
    return response.json()["_id"]

def test_get_shaders():
    """Test listing shaders"""
    response = requests.get(f"{BASE_URL}/api/shaders")
    data = response.json()
    print(f"List: {len(data)} shaders")
    assert response.status_code == 200

def test_get_shader(shader_id):
    """Test getting a specific shader"""
    response = requests.get(f"{BASE_URL}/api/shaders/{shader_id}")
    print(f"Get: {response.json()['name']}")
    assert response.status_code == 200

def test_generate_batch():
    """Test batch generation"""
    config = {"count": 5, "category": "test-generated"}
    response = requests.post(f"{BASE_URL}/api/generate-shaders", json=config)
    data = response.json()
    print(f"Generated: {data['generated']} shaders")
    assert response.status_code == 200

if __name__ == "__main__":
    print("🧪 Testing Shader AI App API...\n")
    
    try:
        test_root()
        shader_id = test_create_shader()
        test_get_shaders()
        test_get_shader(shader_id)
        test_generate_batch()
        print("\n✅ All tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
