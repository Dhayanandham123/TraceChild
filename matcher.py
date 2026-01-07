import face_recognition
import numpy as np
import cv2

def match_faces(known_img_path, unknown_img_path):
    try:
        known_image = face_recognition.load_image_file(known_img_path)
        unknown_image = face_recognition.load_image_file(unknown_img_path)

        known_encodings = face_recognition.face_encodings(known_image)
        unknown_encodings = face_recognition.face_encodings(unknown_image)

        if not known_encodings or not unknown_encodings:
            return 0  

        
        distance = face_recognition.face_distance([known_encodings[0]], unknown_encodings[0])[0]
        confidence = (1 - distance) * 100

        return round(confidence, 2)

    except Exception as e:
        print(f"[ERROR] Matching failed: {e}")
        return 0
