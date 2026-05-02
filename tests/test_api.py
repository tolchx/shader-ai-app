"""
Tests for Shader AI App API
"""

import pytest
import requests
import json

BASE_URL = "http://localhost:8000"


class TestAPI:
    """Test suite for API endpoints"""

    def test_root(self):
        """Test root endpoint"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    def test_create_shader(self):
        """Test creating a shader"""
        shader = {
            "name": "Test Shader",
            "code": "precision highp float;\nuniform float u_time;\nvoid main() { gl_FragColor = vec4(1.0); }",
            "category": "test",
            "tags": ["test", "simple"],
            "description": "A simple test shader"
        }
        response = requests.post(f"{BASE_URL}/api/shaders", json=shader)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Shader"
        assert "_id" in data
        return data["_id"]

    def test_get_shaders(self):
        """Test listing shaders"""
        response = requests.get(f"{BASE_URL}/api/shaders")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_shader(self):
        """Test getting a specific shader"""
        # First create a shader
        shader_id = self.test_create_shader()
        
        # Then get it
        response = requests.get(f"{BASE_URL}/api/shaders/{shader_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["_id"] == shader_id

    def test_update_shader(self):
        """Test updating a shader"""
        shader_id = self.test_create_shader()
        
        update_data = {
            "name": "Updated Shader",
            "code": "precision highp float;\nvoid main() { gl_FragColor = vec4(0.0); }",
            "category": "updated",
            "tags": ["updated"],
            "description": "Updated description"
        }
        
        response = requests.put(f"{BASE_URL}/api/shaders/{shader_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Shader"

    def test_delete_shader(self):
        """Test deleting a shader"""
        shader_id = self.test_create_shader()
        
        response = requests.delete(f"{BASE_URL}/api/shaders/{shader_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        response = requests.get(f"{BASE_URL}/api/shaders/{shader_id}")
        assert response.status_code == 404

    def test_like_shader(self):
        """Test liking a shader"""
        shader_id = self.test_create_shader()
        
        response = requests.post(f"{BASE_URL}/api/shaders/{shader_id}/like")
        assert response.status_code == 200
        data = response.json()
        assert "likes" in data
        assert data["likes"] > 0

    def test_generate_batch(self):
        """Test batch generation"""
        config = {"count": 5, "category": "test-generated"}
        response = requests.post(f"{BASE_URL}/api/generate-shaders", json=config)
        assert response.status_code == 200
        data = response.json()
        assert data["generated"] == 5
        assert len(data["shaders"]) == 5

    def test_upload_image(self):
        """Test image upload"""
        # Create a simple test image
        from PIL import Image
        import io
        
        img = Image.new('RGB', (100, 100), color='red')
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        files = {'file': ('test.png', img_byte_arr, 'image/png')}
        response = requests.post(f"{BASE_URL}/api/upload", files=files)
        assert response.status_code == 200
        data = response.json()
        assert "image_id" in data
        assert "path" in data


class TestShaderGenerator:
    """Test suite for shader generator"""

    def test_generate_shader(self):
        """Test shader generation"""
        import sys
        sys.path.insert(0, 'backend')
        from shader_generator import generate_shader
        
        shader = generate_shader(0, "test")
        assert "name" in shader
        assert "code" in shader
        assert "category" in shader
        assert "tags" in shader
        assert "gl_FragColor" in shader["code"]

    def test_generate_batch(self):
        """Test batch generation"""
        import sys
        sys.path.insert(0, 'backend')
        from shader_generator import generate_batch
        
        shaders = generate_batch(10)
        assert len(shaders) == 10
        for shader in shaders:
            assert "name" in shader
            assert "code" in shader


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
