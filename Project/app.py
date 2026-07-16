import os
import json
import logging
from datetime import datetime

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

from config import config
from predict import predict_flood

app = Flask(__name__)
app.config.from_object(config)

db = SQLAlchemy(app)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class Prediction(db.Model):
    __tablename__ = "predictions"

    id              = db.Column(db.Integer, primary_key=True)
    timestamp       = db.Column(db.DateTime, default=datetime.utcnow)
    annual_rainfall = db.Column(db.Float)
    cloud_vis       = db.Column(db.Float)
    june_rain       = db.Column(db.Float)
    july_rain       = db.Column(db.Float)
    aug_rain        = db.Column(db.Float)
    sept_rain       = db.Column(db.Float)
    temperature     = db.Column(db.Float)
    humidity        = db.Column(db.Float)
    result          = db.Column(db.String(20))
    probability     = db.Column(db.Float)
    confidence      = db.Column(db.String(10))

    def to_dict(self):
        return {
            "id":          self.id,
            "timestamp":   self.timestamp.strftime("%Y-%m-%d %H:%M"),
            "result":      self.result,
            "probability": self.probability,
            "confidence":  self.confidence,
            "humidity":    self.humidity,
            "temperature": self.temperature,
        }


with app.app_context():
    db.create_all()


def _parse_float(val, name):
    try:
        return float(val)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid value for {name}: '{val}'")


def _load_model_results():
    path = os.path.join("static", "images", "model_results.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []


@app.route("/")
def index():
    total = Prediction.query.count()
    flood = Prediction.query.filter_by(result="Flood Likely").count()
    return render_template("index.html", total=total, flood=flood, safe=total - flood)


@app.route("/prediction", methods=["GET", "POST"])
def prediction():
    if request.method == "GET":
        return render_template("prediction.html")

    try:
        features = {
            "AnnualRainfall":    _parse_float(request.form.get("annual_rainfall"),    "Annual Rainfall"),
            "CloudVisibility":   _parse_float(request.form.get("cloud_visibility"),   "Cloud Visibility"),
            "JuneRainfall":      _parse_float(request.form.get("june_rainfall"),      "June Rainfall"),
            "JulyRainfall":      _parse_float(request.form.get("july_rainfall"),      "July Rainfall"),
            "AugustRainfall":    _parse_float(request.form.get("august_rainfall"),    "August Rainfall"),
            "SeptemberRainfall": _parse_float(request.form.get("september_rainfall"), "September Rainfall"),
            "Temperature":       _parse_float(request.form.get("temperature"),        "Temperature"),
            "Humidity":          _parse_float(request.form.get("humidity"),           "Humidity"),
        }
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("prediction"))

    result = predict_flood(features)

    record = Prediction(
        annual_rainfall = features["AnnualRainfall"],
        cloud_vis       = features["CloudVisibility"],
        june_rain       = features["JuneRainfall"],
        july_rain       = features["JulyRainfall"],
        aug_rain        = features["AugustRainfall"],
        sept_rain       = features["SeptemberRainfall"],
        temperature     = features["Temperature"],
        humidity        = features["Humidity"],
        result          = result["label"],
        probability     = result["probability"],
        confidence      = result["confidence"],
    )
    db.session.add(record)
    db.session.commit()
    logger.info("Prediction saved: id=%d result=%s", record.id, record.result)

    return render_template(
        "prediction.html",
        result=result,
        features=features,
        submitted=True,
    )


@app.route("/dashboard")
def dashboard():
    from sqlalchemy import func
    total   = Prediction.query.count()
    flood   = Prediction.query.filter_by(result="Flood Likely").count()
    safe    = total - flood
    recent  = Prediction.query.order_by(Prediction.timestamp.desc()).limit(10).all()
    model_results = _load_model_results()

    avg_prob     = db.session.query(func.avg(Prediction.probability)).scalar() or 0
    avg_humidity = db.session.query(func.avg(Prediction.humidity)).scalar() or 0
    avg_temp     = db.session.query(func.avg(Prediction.temperature)).scalar() or 0
    flood_rate   = round((flood / total * 100), 1) if total else 0

    trend_data   = Prediction.query.order_by(Prediction.timestamp.desc()).limit(15).all()[::-1]
    trend_labels = [r.timestamp.strftime("%d %b %H:%M") for r in trend_data]
    trend_probs  = [round(r.probability, 1) for r in trend_data]

    return render_template(
        "dashboard.html",
        total=total, flood=flood, safe=safe,
        recent=recent,
        model_results=model_results,
        avg_prob=round(avg_prob, 1),
        avg_humidity=round(avg_humidity, 1),
        avg_temp=round(avg_temp, 1),
        flood_rate=flood_rate,
        trend_labels=trend_labels,
        trend_probs=trend_probs,
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"error": "No JSON body"}), 400
    try:
        features = {col: float(data[col]) for col in config.FEATURE_COLUMNS}
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

    result = predict_flood(features)
    return jsonify(result)


@app.route("/api/history")
def api_history():
    records = Prediction.query.order_by(Prediction.timestamp.desc()).limit(50).all()
    return jsonify([r.to_dict() for r in records])


@app.route("/api/stats")
def api_stats():
    total = Prediction.query.count()
    flood = Prediction.query.filter_by(result="Flood Likely").count()
    return jsonify({"total": total, "flood": flood, "safe": total - flood})


@app.route("/api/download_report")
def download_report():
    import csv
    import io
    from flask import Response

    records = Prediction.query.order_by(Prediction.timestamp.desc()).limit(100).all()
    output  = io.StringIO()
    writer  = csv.writer(output)
    writer.writerow(["ID", "Timestamp", "Result", "Probability", "Confidence",
                     "AnnualRainfall", "CloudVisibility", "Temperature", "Humidity"])
    for r in records:
        writer.writerow([r.id, r.timestamp, r.result, r.probability, r.confidence,
                         r.annual_rainfall, r.cloud_vis, r.temperature, r.humidity])
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=flood_predictions.csv"},
    )


@app.errorhandler(404)
def not_found(e):
    return render_template("index.html", error="Page not found"), 404


@app.errorhandler(500)
def server_error(e):
    logger.error("Server error: %s", e)
    return render_template("index.html", error="Internal server error"), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
