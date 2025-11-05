"""
WSGI entry point for production deployment
"""
from app import app, init_schedulers

# Start background jobs when running under WSGI (gunicorn/production)
init_schedulers()

if __name__ == "__main__":
    app.run()
