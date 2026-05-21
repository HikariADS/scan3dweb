# iPhone Sync Frontend: Technical Specs & Idea

Since you're using another bot to help with the UI, here is the technical "blueprint" it needs to build a professional, high-performance frontend.

---

## 1. Core Idea: "The Digital Bridge"
The frontend should feel like a bridge between the phone and the PC.
- **Desktop View:** Focuses on the **File List** and the **QR Code**. It's the "receiver" dashboard.
- **Mobile View:** Focuses on a **Large Upload Button**. It's the "remote control" for your files.

---

## 2. API Endpoints (The Functions)

### A. Upload File
- **Method:** `POST`
- **URL:** `/api/upload`
- **Body:** `FormData` containing a field named `file`.
- **Note:** Use `XMLHttpRequest` if you want a progress bar, or `fetch` for a simpler implementation.

### B. List Files
- **Method:** `GET`
- **URL:** `/api/files`
- **Returns:** An array of objects: `[{id, original_name, file_size, upload_date}]`.

### C. Real-time Updates (WebSocket)
- **URL:** `ws://[HOST]:[PORT]/api/ws`
- **Message format:** When a new file is uploaded, the server sends:
  ```json
  {"type": "NEW_FILE", "data": {...}}
  ```
- **Action:** When this message arrives, the frontend should trigger a "refresh" of the file list or play a notification sound.

### D. Connection Info
- **URL:** `/api/network-info` -> Returns `{"url": "http://192.168.x.x:8000"}` to show the user where to connect.
- **URL:** `/api/qr` -> Returns a PNG image of the QR code.

---

## 3. UI Implementation Ideas for your Bot

### UX "Wow" Factors:
1.  **Skeleton Screens:** Show gray pulsing bars while the file list is loading from the DB.
2.  **File Type Icons:** Different icons for `.jpg`, `.pdf`, `.mov`.
3.  **Drop Zone Animation:** Make the background glow when a file is dragged over the window.
4.  **Instant Feedback:** When the iPhone finishes uploading, the file should "pop" into the PC list with a subtle animation (e.g., a green highlight that fades).

---

## 4. Example JavaScript Pattern (Clean Fetch)

```javascript
// Function to handle the file upload with progress
async function performUpload(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData
    });
    
    if (response.ok) {
        console.log("Upload successful!");
    }
}

// Function to listen for real-time changes
function setupRealtime() {
    const ws = new WebSocket(`ws://${location.host}/api/ws`);
    ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        if (msg.type === 'NEW_FILE') {
            updateFileList(); // Refresh the UI
            showToast("New file received from iPhone!");
        }
    };
}
```

---

## 5. Environment Readiness
The backend is already set up to serve `index.html` from the `templates/` folder and any CSS/JS from the `static/` folder. Your UI bot can simply overwrite `templates/index.html` to update the entire look.
