# 🔐 Aadhaar Authentication System

An AI-based Aadhaar Authentication System that verifies user identity using OCR and database integration.

---

## 🚀 Project Overview

This project is designed to automate Aadhaar verification.  
It extracts Aadhaar number from an image using OCR and verifies it with stored database records.

The system ensures that only valid users are authenticated.

---

## 🧠 How It Works

1. User uploads an Aadhaar image  
2. Image is processed (grayscale, thresholding)  
3. OCR extracts Aadhaar number  
4. Extracted number is matched with database  
5. System gives result:
   - ✅ Verified  
   - ❌ Not Verified  

---

## 🛠️ Technologies Used

- Python  
- OpenCV (Image Processing)  
- Tesseract OCR  
- Oracle Database  
- Tkinter (GUI)  

---

## 📂 Project Structure
Aadhaar-Auth-System/
│
├── Analysis.py
├── Training.py
├── Database/
│ ├── db_connection.py
│ ├── user_repository.py
│
├── TrainedDataFolder/
├── temp/
├── requirements.txt
└── README.md


---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/aadhaar-auth-system.git
cd aadhaar-auth-system
2. Install dependencies
pip install -r requirements.txt
3. Install Tesseract OCR
Download and install from:
https://github.com/tesseract-ocr/tesseract

▶️ Run the Project
python Analysis.py
📊 Features
Aadhaar number extraction using OCR

Database verification

User-friendly GUI

Fast and automated authentication

⚠️ Limitations
OCR accuracy depends on image quality

Low-light or blurred images may give incorrect results

🔮 Future Scope
Live camera authentication

Mobile application

Improved OCR accuracy

Cloud database integration

📌 Conclusion
This project demonstrates how AI, OCR, and database systems can be combined to create a simple and effective authentication system.

👨‍💻 Author
Tapish & Akshat

⭐ If you like this project
Give it a star ⭐ on GitHub!
## 📸 Demo



![Project Demo](assets/analysis.png)
![alt text](image.png)
![Fraud](assets/analysisfrud.png)
![alt text](image-1.png)
![Database](assets/database1.png)