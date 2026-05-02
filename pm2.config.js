module.exports = {
  apps: [
    {
      name: 'shader-ai-backend',
      script: 'backend/main.py',
      interpreter: 'python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '1G',
      env: {
        NODE_ENV: 'production',
        API_PORT: 8000
      }
    },
    {
      name: 'shader-ai-frontend',
      script: 'npx',
      args: 'serve frontend -p 3000',
      instances: 1,
      autorestart: true,
      watch: false,
      env: {
        NODE_ENV: 'production'
      }
    }
  ]
};
