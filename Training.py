import os
import cv2
import numpy as np
from PIL import Image
import pytesseract

# 🔴 IMPORTANT: Set your tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Create recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()

# Dataset path
path = 'Data1'

# -------- OCR FUNCTION (AADHAAR EXTRACT) --------
def extract_aadhaar(image_path):
    try:
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        text = pytesseract.image_to_string(gray)

        # Extract only numbers (Aadhaar = 12 digit)
        numbers = ''.join(filter(str.isdigit, text))

        if len(numbers) >= 12:
            return numbers[:12]  # first 12 digits

        return None

    except Exception as e:
        print(f"OCR Error: {e}")
        return None


# -------- LOAD DATASET --------
def load_images(dataset_path):
    faces = []
    users = []
    aadhaar_list = []

    image_paths = [os.path.join(dataset_path, f) for f in os.listdir(dataset_path)]

    for img_path in image_paths:
        try:
            face_img = Image.open(img_path).convert('L')
            face_np = np.array(face_img, 'uint8')

            # Model ID
            user_id = len(users)

            # 🔥 Extract Aadhaar from image
            aadhaar_no = extract_aadhaar(img_path)

            if aadhaar_no is None:
                print(f"[SKIP] Aadhaar not found in {img_path}")
                continue

            faces.append(face_np)
            users.append(user_id)
            aadhaar_list.append(aadhaar_no)

            print(f"[INFO] Model ID: {user_id} → Aadhaar: {aadhaar_no}")

        except Exception as e:
            print(f"[ERROR] {img_path}: {e}")

    return users, faces, aadhaar_list


# -------- DATABASE INSERT --------
from Database.db_connection import get_connection

def insert_into_db(users, aadhaar_list):
    conn = get_connection()
    cursor = conn.cursor()

    for model_id, aadhaar in zip(users, aadhaar_list):
        try:
            # Insert user (if not exists)
            cursor.execute("""
                MERGE INTO AADHAAR_USERS a
                USING (SELECT :aadhaar AS aadhaar_no FROM dual) b
                ON (a.AADHAAR_NO = b.aadhaar_no)
                WHEN NOT MATCHED THEN
                INSERT (AADHAAR_NO, NAME, STATUS)
                VALUES (:aadhaar, :name, 'ACTIVE')
            """, {"aadhaar": aadhaar, "name": f"User_{model_id}"})

            # Insert mapping
            cursor.execute("""
                MERGE INTO MODEL_MAP m
                USING (SELECT :id AS model_id FROM dual) b
                ON (m.MODEL_ID = b.model_id)
                WHEN NOT MATCHED THEN
                INSERT (MODEL_ID, AADHAAR_NO)
                VALUES (:id, :aadhaar)
            """, {"id": model_id, "aadhaar": aadhaar})

        except Exception as e:
            print(f"DB Error: {e}")

    conn.commit()
    cursor.close()
    conn.close()

    print("✅ Database updated successfully!")


# -------- MAIN --------
users, faces, aadhaar_list = load_images(path)

if len(faces) == 0:
    print("❌ No valid images found.")
    exit()

print("\n[INFO] Training model...")
recognizer.train(faces, np.array(users))

os.makedirs("TrainedDataFolder", exist_ok=True)
recognizer.save("TrainedDataFolder/TraningData.yml")

print("✅ Training completed!")

# 🔥 Insert into DB
insert_into_db(users, aadhaar_list)

cv2.destroyAllWindows()