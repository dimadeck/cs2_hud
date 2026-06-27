import json
import os
from datetime import datetime
from fastapi import FastAPI, Request

app = FastAPI()
EVENT_DIR_NAME = os.path.join('events', f'events_{datetime.now().strftime("%d%m%Y")}')
os.makedirs(EVENT_DIR_NAME, exist_ok=True)


def log_event(data: dict):
    event_filename = os.path.join(EVENT_DIR_NAME, f'{datetime.now().strftime("%H%M%S")}.json')
    with open(event_filename, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.post("/get_event")
async def register_event(request: Request):
    data = await request.json()
    try:
        log_event(data)
    except Exception as e:
        print(e)
        print(json.dumps(data, indent=2))
    return {"status": "success", "received_data": data}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
