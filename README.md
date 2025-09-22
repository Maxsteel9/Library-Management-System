# 📚 Library Management System (Web)

A simple web-based Library Management System built with **Flask (Python)**, providing features for users to register, log in, and manage books, while admins can oversee the library collection.

---

## 🚀 Features

- **User Features**
  - User Registration & Login
  - Browse and search books
  - Borrow and return books

- **Admin Features**
  - Admin login with dashboard
  - Add, update, and delete books
  - Manage users and borrowed books

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask  
- **Frontend:** HTML, CSS (Jinja2 Templates)  
- **Database:** MySQL (schema provided in `library_db.sql`)  

---

## 📂 Project Structure

```
Library-Management-System-Web/
│── app.py                 # Main application file
│── models.py              # Database models
│── requirements.txt       # Python dependencies
│── library_db.sql         # Database schema
│── templates/             # HTML templates
│   ├── layout.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   └── add_book.html
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-username/Library-Management-System-Web.git
cd Library-Management-System-Web
```

### 2️⃣ Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows

pip install -r requirements.txt
```

### 3️⃣ Setup Database
- Create a MySQL database (e.g., `library_db`).
- Import the schema:
  ```bash
  mysql -u root -p library_db < library_db.sql
  ```
- Update `app.py` / `models.py` with your database credentials.

### 4️⃣ Run the Application
```bash
python app.py
```
Visit: [http://localhost:5000](http://localhost:5000)

---

## 🔑 Default Admin
- Username: `admin`  
- Password: `admin123` *(you can change in DB)*  

---

## 🤝 Contributing
Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to change.

---

## 📜 License
This project is licensed under the **MIT License**.

