#!/bin/bash

if [ -z "$1" ]; then
    echo "Usage: ./restore.sh <backup_directory>"
    echo "Example: ./restore.sh backups/dump_20240101_120000"
    exit 1
fi

echo "🔄 Restoring Shader AI App database..."

# Restore from dump
mongorestore --db shader_ai_app "$1/shader_ai_app"

echo "✅ Restore completed!"
echo "   Source: $1"
