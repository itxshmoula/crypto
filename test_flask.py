from simple_app import app
import json

# Create a test client
with app.test_client() as client:
    # Test the /api/signals endpoint
    response = client.get('/api/signals')
    print(f"Status code: {response.status_code}")
    print(f"Response data: {response.get_json()}")