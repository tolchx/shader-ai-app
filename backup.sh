#!/bin/bash

echo "💾 Backing up Shader AI App database..."

# Create backup directory
mkdir -p backups

# Generate timestamp
timestamp=$(date +%Y%m%d_%H%M%S)
backup_file="backups/shader_ai_app_${timestamp}.json"

# Export MongoDB data
mongodump --db shader_ai_app --out "backups/dump_${timestamp}"

# Also export as JSON for readability
mongoexport --db shader_ai_app --collection shaders --out "${backup_file}"

echo "✅ Backup completed!"
echo "   Dump: backups/dump_${timestamp}/"
echo "   JSON: ${backup_file}"
