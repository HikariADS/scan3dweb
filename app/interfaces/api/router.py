from fastapi import APIRouter, Depends, UploadFile, File, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.interfaces.controllers.file_controller import FileController
from app.infrastructure.websocket_manager import manager
import socket
import qrcode
import io
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    controller = FileController(db)
    result = await controller.save_file(file.file, file.filename, file.content_type)
    return {"status": "success", "file_id": result.id}

@router.get("/files")
async def list_files(db: Session = Depends(get_db)):
    controller = FileController(db)
    return controller.get_all_files()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.get("/qr")
async def get_qr():
    # Get local IP address
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    
    import os
    port = os.getenv("SERVER_PORT", "8000")
    url = f"http://{IP}:{port}"
    
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")

@router.get("/network-info")
async def get_network_info():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    
    import os
    port = os.getenv("SERVER_PORT", "8000")
    return {"ip": IP, "port": port, "url": f"http://{IP}:{port}"}
