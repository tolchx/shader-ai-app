# Troubleshooting Guide

## Installation Issues

### MongoDB not starting
**Problem**: `mongod` command not found or fails to start

**Solution**:
```bash
# Ubuntu/Debian
sudo apt-get install mongodb

# macOS
brew install mongodb-community
brew services start mongodb-community

# Windows
# Download from https://www.mongodb.com/try/download/community
```

### Python dependencies fail to install
**Problem**: `uv pip install` fails

**Solution**:
```bash
# Update uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or use pip
pip install -r backend/requirements.txt
```

## Runtime Issues

### Backend won't start
**Problem**: `uvicorn` fails with errors

**Solution**:
1. Check MongoDB is running: `pgrep mongod`
2. Check port 8000 is free: `lsof -i :8000`
3. Check logs for errors

### Frontend shows blank page
**Problem**: Nothing loads in browser

**Solution**:
1. Check backend is running
2. Open browser console for errors
3. Verify WebGL is supported: https://get.webgl.org/

### WebGL errors
**Problem**: Shaders don't compile or show black screen

**Solution**:
1. Check shader code syntax
2. Ensure all uniforms are declared
3. Try a simple shader first

## Connection Issues

### Can't connect to WebSocket
**Problem**: Real-time features don't work

**Solution**:
1. Check firewall settings
2. Verify CORS configuration
3. Check browser console for errors

### MongoDB connection refused
**Problem**: Backend can't connect to database

**Solution**:
```bash
# Check MongoDB status
sudo systemctl status mongod

# Restart MongoDB
sudo systemctl restart mongod

# Check connection
mongo --eval "db.runCommand({ connectionStatus: 1 })"
```

## Performance Issues

### Slow shader compilation
**Problem**: Shaders take long to compile

**Solution**:
- Reduce complexity
- Optimize loops
- Use simpler math

### High CPU usage
**Problem**: Browser tab uses too much CPU

**Solution**:
- Reduce canvas resolution
- Lower frame rate
- Close unused tabs

## Still Having Issues?

1. Check [FAQ.md](FAQ.md)
2. Search [existing issues](https://github.com/tolch/shader-ai-app/issues)
3. Open a new issue with:
   - Error messages
   - Steps to reproduce
   - Environment details
