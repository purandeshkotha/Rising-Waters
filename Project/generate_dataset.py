import numpy as np
import pandas as pd
import os

np.random.seed(42)
n = 1500

annual   = np.random.uniform(500, 3000, n)
cloud    = np.random.uniform(0.1, 1.0, n)
june     = np.random.uniform(50, 600, n)
july     = np.random.uniform(80, 700, n)
august   = np.random.uniform(80, 700, n)
sept     = np.random.uniform(50, 500, n)
temp     = np.random.uniform(20, 45, n)
humidity = np.random.uniform(30, 100, n)

score = (
    (annual   - 500)  / 2500 * 0.30 +
    cloud              * 0.15 +
    (june     - 50)   / 550  * 0.10 +
    (july     - 80)   / 620  * 0.15 +
    (august   - 80)   / 620  * 0.15 +
    (sept     - 50)   / 450  * 0.05 +
    (humidity - 30)   / 70   * 0.10
)
noise = np.random.normal(0, 0.05, n)
prob  = 1 / (1 + np.exp(-10 * (score + noise - 0.55)))
flood = (prob > 0.5).astype(int)

df = pd.DataFrame({
    "AnnualRainfall":   np.round(annual, 2),
    "CloudVisibility":  np.round(cloud, 3),
    "JuneRainfall":     np.round(june, 2),
    "JulyRainfall":     np.round(july, 2),
    "AugustRainfall":   np.round(august, 2),
    "SeptemberRainfall":np.round(sept, 2),
    "Temperature":      np.round(temp, 2),
    "Humidity":         np.round(humidity, 2),
    "Flood":            flood,
})

os.makedirs("dataset", exist_ok=True)
df.to_csv("dataset/flood_dataset.csv", index=False)
print(f"Dataset created: {len(df)} rows | Flood={flood.sum()} | No-Flood={n - flood.sum()}")
