import os
import io
import torch
import cv2
import numpy as np
from typing import Optional
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from PIL import Image
import base64
from model import get_model
from utils import get_random_mri_pair, preprocess_image, postprocess_image, calculate_metrics

app = FastAPI(title="MRI Denoising API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = get_model().to(device)
model.eval()

# Check for pre-trained weights, otherwise use random init for demo
# In a real scenario, we'd load model.pth here
MODEL_WEIGHTS = "model.pth"
if os.path.exists(MODEL_WEIGHTS):
    model.load_state_dict(torch.load(MODEL_WEIGHTS, map_location=device))

@app.get("/")
async def root():
    return {"message": "MRI Denoising API is running"}

@app.get("/random-mri")
async def get_random_mri():
    aug_path, orig_path = get_random_mri_pair()
    if not aug_path:
        return {"error": "No images found"}
    
    # We return the paths or just the class/name. 
    # For now, let's return a unique ID or class/name info
    return {
        "class": os.path.basename(os.path.dirname(aug_path)),
        "filename": os.path.basename(aug_path),
        "aug_path": aug_path,
        "orig_path": orig_path
    }

@app.post("/denoise")
async def denoise_image(file: UploadFile = File(...), orig_path: Optional[str] = None):
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
    
    if img is None:
        return {"error": "Invalid image"}
    
    # Process
    img_resized = cv2.resize(img, (224, 224))
    img_norm = img_resized.astype(np.float32) / 255.0
    input_tensor = torch.from_numpy(img_norm).unsqueeze(0).unsqueeze(0).to(device)
    
    with torch.no_grad():
        output_tensor = model(input_tensor)
    
    output_img = postprocess_image(output_tensor)
    
    # Calculate metrics if original path is provided
    psnr_val, ssim_val = None, None
    if orig_path and os.path.exists(orig_path):
        clean_img = cv2.imread(orig_path, cv2.IMREAD_GRAYSCALE)
        if clean_img is not None:
            clean_img = cv2.resize(clean_img, (224, 224))
            psnr_val, ssim_val = calculate_metrics(clean_img, output_img)
    
    # Encode back to PNG and then Base64
    _, buffer = cv2.imencode(".png", output_img)
    img_base64 = base64.b64encode(buffer).decode('utf-8')
    
    return {
        "image": f"data:image/png;base64,{img_base64}",
        "metrics": {
            "psnr": f"{psnr_val:.2f} dB" if psnr_val is not None else "N/A",
            "ssim": f"{ssim_val:.4f}" if ssim_val is not None else "N/A"
        }
    }

@app.get("/image")
async def get_image(path: str):
    if not os.path.exists(path):
        return {"error": "File not found"}
    
    img = cv2.imread(path)
    _, buffer = cv2.imencode(".png", img)
    return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/png")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
