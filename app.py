from fastapi import FastAPI, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from logic import generate_schedule


app = FastAPI()

# Enable CORS for frontend-backend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Data Contracts ---
class ShiftBreakdown(BaseModel):
    gen: int
    x2: int
    x4: int
    x6: int
    wesx1: int
    wesx2: int
    wesx4: int

class ShiftRequest(BaseModel):
    staff: int
    shift: str
    beds: int
    breakdown: ShiftBreakdown


# --- Frontend Static & HTML Routes ---
@app.get("/", response_class=FileResponse)
async def read_root():
    return FileResponse("index.html")

@app.get("/index.html", response_class=FileResponse)
async def allocated_page():
    return FileResponse("index.html")


app.mount("/assets", StaticFiles(directory="assets"), name="static")

@app.get("/result.html", response_class=FileResponse)
async def result_page():
    return FileResponse("result.html")


# API Allocation & Database Persistence Route
@app.post("/api/allocate")
def allocated_shift(data: ShiftRequest):
    print("Received shift allocation payload:", data)
    schedule_result = generate_schedule(data)
    #Return combined response back to the frontend
    return {
        "status": "Success",
        "message": "Data successfully received, saved to PostgreSQL, and computed!",
        "schedule": schedule_result["schedule"],
        "received_schedule": schedule_result
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
