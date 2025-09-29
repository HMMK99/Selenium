from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import JSONResponse
from PIL import Image
import numpy as np
import uvicorn
import io

app = FastAPI()

@app.post("/classify")
async def classify(image: UploadFile, description: str = Form(...)):
    # Read image bytes and open with PIL
    print('ok')
    image_bytes = await image.read()
    img = Image.open(io.BytesIO(image_bytes)).convert("L")  # grayscale

    # Convert to numpy and calculate mean brightness
    img_array = np.array(img)
    avg_brightness = img_array.mean()

    # Return true/false depending on threshold
    result = avg_brightness > 100

    return JSONResponse({
    "result": bool(result),      # convert numpy.bool_ → Python bool
    "avg_brightness": float(avg_brightness)
    })

    # return JSONResponse({"result": result, "avg_brightness": float(avg_brightness)})

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
