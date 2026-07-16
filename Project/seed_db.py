"""seed_db.py - Seed the database with sample predictions."""
from app import app, db, Prediction
from predict import predict_flood

SAMPLES = [
    {"AnnualRainfall": 2800, "CloudVisibility": 0.9,  "JuneRainfall": 500, "JulyRainfall": 620,
     "AugustRainfall": 590, "SeptemberRainfall": 310, "Temperature": 33, "Humidity": 92},
    {"AnnualRainfall": 800,  "CloudVisibility": 0.3,  "JuneRainfall": 100, "JulyRainfall": 120,
     "AugustRainfall": 110, "SeptemberRainfall": 80,  "Temperature": 28, "Humidity": 55},
    {"AnnualRainfall": 2200, "CloudVisibility": 0.8,  "JuneRainfall": 400, "JulyRainfall": 550,
     "AugustRainfall": 500, "SeptemberRainfall": 250, "Temperature": 35, "Humidity": 88},
    {"AnnualRainfall": 600,  "CloudVisibility": 0.2,  "JuneRainfall": 80,  "JulyRainfall": 90,
     "AugustRainfall": 85,  "SeptemberRainfall": 60,  "Temperature": 25, "Humidity": 45},
    {"AnnualRainfall": 3000, "CloudVisibility": 0.95, "JuneRainfall": 580, "JulyRainfall": 680,
     "AugustRainfall": 650, "SeptemberRainfall": 400, "Temperature": 36, "Humidity": 95},
    {"AnnualRainfall": 700,  "CloudVisibility": 0.25, "JuneRainfall": 90,  "JulyRainfall": 100,
     "AugustRainfall": 95,  "SeptemberRainfall": 70,  "Temperature": 27, "Humidity": 50},
]

with app.app_context():
    db.create_all()
    for s in SAMPLES:
        r = predict_flood(s)
        rec = Prediction(
            annual_rainfall=s["AnnualRainfall"],
            cloud_vis=s["CloudVisibility"],
            june_rain=s["JuneRainfall"],
            july_rain=s["JulyRainfall"],
            aug_rain=s["AugustRainfall"],
            sept_rain=s["SeptemberRainfall"],
            temperature=s["Temperature"],
            humidity=s["Humidity"],
            result=r["label"],
            probability=r["probability"],
            confidence=r["confidence"],
        )
        db.session.add(rec)
    db.session.commit()

    total = Prediction.query.count()
    flood = Prediction.query.filter_by(result="Flood Likely").count()
    result_str = "total=%d flood=%d safe=%d" % (total, flood, total - flood)
    open("dbcheck.txt", "w").write(result_str)
    print(result_str)
