import asyncio
from winsdk.windows.media.ocr import OcrEngine
from winsdk.windows.graphics.imaging import BitmapDecoder
from winsdk.windows.storage import StorageFile
import mss
import os

async def test():
    print("Taking screenshot...")
    # Capture screen
    with mss.mss() as sct:
        monitor = sct.monitors[1] # Primary monitor
        filename = sct.shot(mon=1, output="desktop-shot.png")
    
    print("Initializing OCR...")
    # Load via WinRT
    file = await StorageFile.get_file_from_path_async(os.path.abspath("desktop-shot.png"))
    stream = await file.open_async(0) 
    decoder = await BitmapDecoder.create_async(stream)
    software_bitmap = await decoder.get_software_bitmap_async()
    
    # OCR
    engine = OcrEngine.try_create_from_user_profile_languages()
    if engine is None:
        print("Failed to initialize OcrEngine")
        return
        
    print("Running RecognizeAsync...")
    result = await engine.recognize_async(software_bitmap)
    
    print("--- Detected text ---")
    truncated = result.text[:200]
    print(truncated)
    print("...")

if __name__ == "__main__":
    asyncio.run(test())
