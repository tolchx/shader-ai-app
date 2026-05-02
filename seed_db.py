#!/usr/bin/env python3
"""
Seed the database with sample shaders
"""

import sys
sys.path.insert(0, 'backend')

from pymongo import MongoClient
from sample_shaders import seed_database

print("🌱 Seeding database...")

client = MongoClient("mongodb://localhost:27017")
db = client.shader_ai_app

# Clear existing shaders
db.shaders.delete_many({})
print("🗑️  Cleared existing shaders")

# Seed with samples
seed_database(db.shaders)

print("✅ Database seeded successfully!")
print(f"📊 Total shaders: {db.shaders.count_documents({})}")
