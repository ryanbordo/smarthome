from face_recognition import load_image_file, face_encodings
import pickle
from pathlib import Path

IMAGES_DIR = Path(__file__).parent / "images"
ENCODINGS_PATH = Path(__file__).parent / "encodings.pkl"


def get_encodings() -> list:
    if ENCODINGS_PATH.exists():
        with open(ENCODINGS_PATH, "rb") as file:
            encodings = pickle.load(file)
    else:
        encodings = [
            face_encodings(load_image_file(image)) for image in IMAGES_DIR.iterdir()
        ]
        with open(ENCODINGS_PATH, "wb") as file:
            pickle.dump(encodings, file)

    return encodings
