import warnings
import pickle
from pathlib import Path
import cv2
import datetime

warnings.filterwarnings(
    "ignore",
    message="pkg_resources",
)

from face_recognition import load_image_file, face_encodings, compare_faces

IMAGES_DIR = Path(__file__).parent.parent.parent / "images"
ENCODINGS_DIR = Path(__file__).parent.parent.parent / "encodings"
CAPTURES_DIR = Path(__file__).parent.parent.parent / "captures"
CAPTURES_DIR.mkdir(exist_ok=True)


def _get_timestamp_file_path():
    now = datetime.datetime.now()
    return CAPTURES_DIR / now.strftime("%Y-%m-%d_%H%M%S.jpg")

def _get_encodings() -> list:
    ENCODINGS_DIR.mkdir(exist_ok=True)
    encodings_file_path = ENCODINGS_DIR / "encodings.pkl"
    if encodings_file_path.exists():
        with open(encodings_file_path, "rb") as file:
            encodings = pickle.load(file)
    else:
        encodings = [
            encoding 
            for image in IMAGES_DIR.iterdir() 
            if image.is_file()
            for encoding in face_encodings(load_image_file(image)) 
            if encoding is not None
        ]
        with open(encodings_file_path, "wb") as file:
            pickle.dump(encodings, file)

    return encodings

def is_image_match(image) -> bool:

    capture_file_path = _get_timestamp_file_path()
    cv2.imwrite(capture_file_path, image)

    capture_encodings = face_encodings(load_image_file(capture_file_path))
    if not capture_encodings:
        capture_file_path.unlink()
        return False
    
    compared_results =  compare_faces(_get_encodings(), capture_encodings[0])
    return any(compared_results)
