import os
import io
import base64
import mimetypes
from PIL import Image

# Check for cryptography libraries
try:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:
    print("Error: Missing 'cryptography' library.")

# Constants
MAX_IMAGE_SIZE_BYTES = 500 * 1024
MAX_IMAGE_WIDTH = 1200
COMPRESSION_QUALITY = 80
DEFAULT_FINAL_IMG = 'https://images.unsplash.com/photo-1529333166437-7750a6dd5a70?q=80&w=600'
DEFAULT_WELCOME_IMG = 'https://images.unsplash.com/photo-1513151233558-d860c5398176?q=80&w=600'

def process_image(file_path, default_url=None):
    """
    Reads an image from a path, resizes/compresses it if needed,
    and returns a base64 data URL.
    """
    if not file_path or not os.path.exists(file_path):
        return default_url if default_url else 'https://via.placeholder.com/400?text=No+Image'

    try:
        file_size = os.path.getsize(file_path)
        mime_type = "image/png"
        image_bytes = None

        if file_size > MAX_IMAGE_SIZE_BYTES:
            # Compress large images
            with Image.open(file_path) as img:
                if img.width > MAX_IMAGE_WIDTH:
                    ratio = MAX_IMAGE_WIDTH / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((MAX_IMAGE_WIDTH, new_height), Image.Resampling.LANCZOS)

                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality=COMPRESSION_QUALITY, optimize=True)
                image_bytes = buffer.getvalue()
                mime_type = "image/jpeg"
        else:
            mime, _ = mimetypes.guess_type(file_path)
            if mime: mime_type = mime
            with open(file_path, "rb") as f:
                image_bytes = f.read()

        b64_str = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:{mime_type};base64,{b64_str}"

    except Exception as e:
        print(f"Error processing image: {e}")
        return 'https://via.placeholder.com/400?text=Error'

def process_audio(file_path):
    """
    Reads an audio file and returns a base64 data URL.
    Returns None if no file or error.
    """
    if not file_path or not os.path.exists(file_path):
        return None
    
    try:
        # Simple size check warn
        if os.path.getsize(file_path) > 5 * 1024 * 1024:
            print("Warning: Audio file is large. Loading time may be affected.")
            
        with open(file_path, "rb") as f:
            audio_bytes = f.read()
            
        mime, _ = mimetypes.guess_type(file_path)
        if not mime: mime = "audio/mpeg"
        
        b64_str = base64.b64encode(audio_bytes).decode('utf-8')
        return f"data:{mime};base64,{b64_str}"
    except Exception as e:
        print(f"Audio processing error: {e}")
        return None

def aes_encrypt(data, password):
    """
    Encrypts string data using AES-GCM with a key derived from the password.
    """
    try:
        salt = os.urandom(16)
        iv = os.urandom(12)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=16,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(password.encode())
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(iv, data.encode('utf-8'), None)
        return base64.b64encode(salt + iv + ciphertext).decode('utf-8')
    except Exception as e:
        raise RuntimeError(f"Encryption failed: {e}")