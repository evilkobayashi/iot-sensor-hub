import asyncio, json, os, sqlite3, time
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import paho.mqtt.client as mqtt
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse

load_dotenv()
DB = "hub.db"

def init_db():
    with sqlite3.connect(DB) as cx:
        cx.execute("""CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT, node TEXT, metric TEXT,
            value REAL, ts INTEGER)""")
        cx.execute("CREATE INDEX IF NOT EXISTS idx_node ON readings(location, node, metric, ts)")

def insert(location, node, metric, value):
    with sqlite3.connect(DB) as cx:
        cx.execute("INSERT INTO readings(location,node,metric,value,ts) VALUES(?,?,?,?,?)",
                   (location, node, metric, float(value), int(time.time())))

def latest():
    with sqlite3.connect(DB) as cx:
        cx.row_factory = sqlite3.Row
        rows = cx.execute("""
            SELECT location, node, metric, value, ts
            FROM readings r
            WHERE ts = (SELECT MAX(ts) FROM readings r2
                        WHERE r2.location=r.location AND r2.node=r.node AND r2.metric=r.metric)
            ORDER BY location, node, metric""").fetchall()
        return [dict(r) for r in rows]

_client: mqtt.Client | None = None

def start_mqtt():
    global _client
    broker = os.getenv("MQTT_BROKER", "localhost")
    port = int(os.getenv("MQTT_PORT", "1883"))

    def on_message(client, userdata, msg):
        parts = msg.topic.split("/")
        if len(parts) >= 4:
            _, location, node, metric = parts[:4]
            try:
                insert(location, node, metric, msg.payload.decode())
            except Exception:
                pass

    _client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    _client.on_message = on_message
    _client.connect(broker, port, 60)
    _client.subscribe("sensors/#")
    _client.loop_start()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_mqtt()
    yield
    if _client:
        _client.loop_stop()

app = FastAPI(title="IoT Sensor Hub", lifespan=lifespan)

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    with open("dashboard/index.html") as f:
        return f.read()

@app.get("/api/latest")
async def api_latest():
    return latest()

@app.get("/events")
async def events():
    async def stream():
        while True:
            yield f"data: {json.dumps(latest())}\n\n"
            await asyncio.sleep(5)
    return StreamingResponse(stream(), media_type="text/event-stream")
