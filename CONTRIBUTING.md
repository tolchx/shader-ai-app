# Contributing to Shader AI App

Thank you for your interest in contributing! 🎉

## Development Setup

1. Fork and clone the repository
2. Run `./install.sh` to set up the environment
3. Start MongoDB: `mongod --dbpath data/db`
4. Start the backend: `cd backend && uvicorn main:app --reload`
5. Start the frontend: `cd frontend && python -m http.server 3000`

## Code Style

- Python: Follow PEP 8
- JavaScript: Use ES6+ features
- HTML/CSS: Use Tailwind CSS classes

## Adding New Shader Templates

To add new shader generation templates:

1. Edit `backend/shader_generator.py`
2. Add your template to the `TEMPLATES` dictionary
3. Add any new parameters needed
4. Test with `python backend/shader_generator.py`

## API Changes

If you modify the API:

1. Update `API.md` documentation
2. Add tests to `test_api.py`
3. Ensure backward compatibility

## Submitting Changes

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## Questions?

Open an issue or join our chat!
