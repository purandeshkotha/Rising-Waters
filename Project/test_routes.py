"""test_routes.py - Integration test for all Flask routes."""
import json
from app import app

client = app.test_client()
lines = []

# GET routes
for route in ['/', '/prediction', '/dashboard', '/about']:
    r = client.get(route)
    lines.append("GET %s -> %d" % (route, r.status_code))

# POST prediction form
form_data = {
    'annual_rainfall': '2500', 'cloud_visibility': '0.85',
    'june_rainfall': '450',    'july_rainfall': '600',
    'august_rainfall': '580',  'september_rainfall': '300',
    'temperature': '32',       'humidity': '88',
}
r = client.post('/prediction', data=form_data, follow_redirects=True)
lines.append("POST /prediction -> %d" % r.status_code)

# POST /api/predict
payload = {
    'AnnualRainfall': 2500, 'CloudVisibility': 0.85,
    'JuneRainfall': 450,    'JulyRainfall': 600,
    'AugustRainfall': 580,  'SeptemberRainfall': 300,
    'Temperature': 32,      'Humidity': 88,
}
r = client.post('/api/predict', data=json.dumps(payload), content_type='application/json')
resp = json.loads(r.data)
lines.append("POST /api/predict -> %d | label=%s | prob=%s" % (
    r.status_code, resp.get('label'), resp.get('probability')))

# GET /api/stats
r = client.get('/api/stats')
stats = json.loads(r.data)
lines.append("GET /api/stats -> %d | total=%s flood=%s safe=%s" % (
    r.status_code, stats.get('total'), stats.get('flood'), stats.get('safe')))

# GET /api/history
r = client.get('/api/history')
history = json.loads(r.data)
lines.append("GET /api/history -> %d | records=%d" % (r.status_code, len(history)))

# GET /api/download_report
r = client.get('/api/download_report')
lines.append("GET /api/download_report -> %d | content-type=%s" % (r.status_code, r.content_type))

output = "\n".join(lines)
print(output)
with open("test_results.txt", "w") as f:
    f.write(output)
