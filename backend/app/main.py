from fastapi import FastAPI

app = FastAPI(
    title="Eviction Defense Navigator API",
    description="Jurisdiction-based tenant resource discovery",
    version="0.1.0"
)


@app.get("/")
def root():
    return {"message": "Eviction Defense Navigator API"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}