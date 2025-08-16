# fastapi_app.py
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as mpl
import base64
from io import BytesIO

app = FastAPI()

# Load dataset once
excel_path = "september_dataset.xlsx"
df = pd.read_excel(excel_path)

@app.get("/")
def root():
    return {"message": "FastAPI Potato Dataset API running!"}

@app.get("/plot")
def plot_graph(state: str = Query(...), commodity: str = Query(...)):
    # Filter data
    indices = df[(df['State'] == state) & (df['Commodity'] == commodity)].index

    if indices.empty:
        return JSONResponse({"error": f"No data found for {commodity} in {state}"}, status_code=404)

    start, end = int(indices[0]), int(indices[-1])
    xval, yval = [], []

    while start <= end:
        yval.append(int(df['Price'].iloc[start]))
        xval.append(str(df['Year'].iloc[start]) + "-" + str(df['Season'].iloc[start]))
        start += 1

    # Generate graph
    fig, ax = mpl.subplots(figsize=(6, 6))
    mpl.style.use('Solarize_Light2')
    ax.grid(True)
    ax.plot(xval, yval, marker="o", mec="r", mfc="b", ls="solid", lw=2, label=f"{commodity} Prices in {state}")

    ax.set_xlabel("Year-Season")
    ax.set_ylabel("Price")
    ax.set_title(f"{commodity} Prices in {state}")
    ax.legend()
    ax.set_xticks(range(len(xval)))
    ax.set_xticklabels(xval, rotation=45, ha="right")
    fig.tight_layout()

    buf = BytesIO()
    mpl.savefig(buf, format="png")
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode("utf-8")

    return {"graph_url": "data:image/png;base64," + image_base64}
