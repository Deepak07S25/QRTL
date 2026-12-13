from fastapi import FastAPI

app = FastAPI(
    title="QRTL - Quant Research & Trading Lab",
    description="Quantitative research and market data platform",
    version="0.1.0"
)

@app.get("/")
def root():
    return {
        "project":"QRTL",
        "status": "running",
        "milestone":"Market Data Foundation"
    }

@app.get("/health")
def health_check():
    return {"status":"healthy"}