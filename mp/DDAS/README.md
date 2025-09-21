# 📁 Data Download Duplication Alert System (DDAS)

> **A Flask-based web application that prevents duplicate file downloads using SHA-256 hash comparison.**

![Status](https://img.shields.io/badge/Status-Ready%20to%20Deploy-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![Flask](https://img.shields.io/badge/Flask-2.3.3-red) ![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-orange)

---

## 🎯 **Project Overview**

DDAS is a smart file download manager that:
- ✅ **Prevents duplicate downloads** by checking file hashes
- ✅ **Saves storage space** and bandwidth
- ✅ **Tracks download history** with timestamps
- ✅ **Provides force download option** when needed
- ✅ **Offers a clean, responsive web interface**

---

## 🏗️ **Project Structure**

```
DDAS/
├── 📄 app.py                 # Main Flask application
├── 📄 requirements.txt       # Python dependencies
├── 📄 database_setup.sql     # MySQL database schema
├── 📄 README.md             # This documentation
├── 📁 templates/
│   └── 📄 index.html        # Web interface (Bootstrap)
└── 📁 downloads/            # Downloaded files storage
```

---

## 🚀 **Quick Start Guide**

### **Prerequisites**
- ✅ Python 3.8 or higher
- ✅ MySQL Server 8.0+ (with MySQL Workbench recommended)
- ✅ Internet connection for file downloads

### **Step 1: Download & Extract**
1. Download the DDAS project folder
2. Extract to your desired location
3. Open terminal/command prompt in the DDAS folder

### **Step 2: Set Up Python Environment**
```bash
# Create virtual environment (recommended)
python -m venv ddas_env

# Activate virtual environment
# Windows:
ddas_env\Scripts\activate
# macOS/Linux:
source ddas_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### **Step 3: Set Up MySQL Database**

#### **Option A: Using MySQL Workbench (Recommended)**
1. **Open MySQL Workbench**
2. **Connect to your local MySQL server**
3. **Open a new SQL tab**
4. **Copy and execute the following SQL:**

```sql
CREATE DATABASE IF NOT EXISTS ddas_db;

USE ddas_db;

CREATE TABLE IF NOT EXISTS download_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    file_name VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL UNIQUE,
    download_timestamp DATETIME NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    INDEX idx_file_size (file_size),
    INDEX idx_file_hash (file_hash)
);

-- Verify setup
SHOW TABLES;
DESCRIBE download_log;
```

#### **Option B: Using Command Line**
```bash
mysql -u root -p
# Enter your MySQL password, then run:
CREATE DATABASE ddas_db;
USE ddas_db;
# Copy the table creation SQL from above
```

### **Step 4: Configure Database Connection**
1. **Open `app.py`** in a text editor
2. **Find this section** (around line 14):
```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'ddas_db',
    'user': 'root',
    'password': 'your_mysql_password'  # Change this!
}
```
3. **Replace `'your_mysql_password'`** with your actual MySQL root password

### **Step 5: Run the Application**
```bash
# Make sure you're in the DDAS folder
python app.py
```

### **Step 6: Access the Application**
Open your web browser and go to:
- **Local access:** http://localhost:5000
- **Network access:** http://127.0.0.1:5000

---

## 🎮 **How to Use**

### **Basic Download Process**
1. **Enter a file URL** in the input field
2. **Click "Download File"**
3. **Wait for the result:**
   - ✅ **Success:** File downloaded and saved
   - ⚠️ **Duplicate Found:** Shows alert with "Download Anyway" option
   - ❌ **Error:** Shows error message

### **Handling Duplicates**
- When a duplicate is detected, you'll see an alert
- **Options:**
  - **Cancel:** Stop the download
  - **Download Anyway:** Force download despite duplication

### **Viewing History**
- Click **"Refresh"** in the Recent Downloads section
- View file names, sizes, and download timestamps

---

## 🔧 **Configuration Options**

### **Database Settings**
Edit `DB_CONFIG` in `app.py`:
```python
DB_CONFIG = {
    'host': 'localhost',        # Database host
    'database': 'ddas_db',      # Database name
    'user': 'root',             # Username
    'password': 'your_password', # Your password
    'port': 3306,               # Port (optional)
}
```

### **Downloads Directory**
Change download location in `app.py`:
```python
DOWNLOADS_DIR = './downloads'  # Change to your preferred path
```

### **Server Settings**
Modify Flask server in `app.py`:
```python
app.run(
    debug=True,          # Set False for production
    host='0.0.0.0',      # Accept all connections
    port=5000            # Change port if needed
)
```

---

## 🛠️ **Troubleshooting**

### **Common Issues & Solutions**

#### **❌ Database Connection Failed**
```
Error: Can't connect to MySQL server on 'localhost:3306'
```
**Solutions:**
- ✅ Check if MySQL service is running
- ✅ Verify database credentials in `app.py`
- ✅ Ensure port 3306 is not blocked

#### **❌ Unknown Database 'ddas_db'**
```
Error: Unknown database 'ddas_db'
```
**Solution:**
- ✅ Run the database setup SQL script

#### **❌ Access Denied for User 'root'**
```
Error: Access denied for user 'root'@'localhost'
```
**Solution:**
- ✅ Check your MySQL root password
- ✅ Update password in `app.py`

#### **❌ Module Not Found**
```
ModuleNotFoundError: No module named 'flask'
```
**Solution:**
- ✅ Activate virtual environment
- ✅ Run `pip install -r requirements.txt`

#### **❌ Permission Denied (Downloads)**
**Solution:**
- ✅ Check write permissions for downloads folder
- ✅ Run as administrator if needed

---

## 💡 **Features Explained**

### **🔍 Smart Duplicate Detection**
1. **Size Check:** First compares file sizes (fast)
2. **Hash Calculation:** Only calculates SHA-256 if sizes match
3. **Database Lookup:** Checks if hash already exists
4. **User Choice:** Offers "Download Anyway" option

### **📊 Download History**
- **Persistent Storage:** All downloads logged in MySQL
- **Metadata Tracking:** Name, size, hash, timestamp, path
- **Quick Access:** View recent 50 downloads

### **🎨 User Interface**
- **Bootstrap 5:** Modern, responsive design
- **Real-time Feedback:** Progress bars and status messages
- **Error Handling:** Clear error messages and recovery options

---

## 🔒 **Security Considerations**

- **URL Validation:** Checks for valid HTTP/HTTPS URLs
- **File Path Safety:** Prevents directory traversal
- **Database Security:** Uses parameterized queries
- **Input Sanitization:** Validates all user inputs

⚠️ **Production Deployment:**
- Change `debug=False` in `app.py`
- Use proper WSGI server (Gunicorn, uWSGI)
- Set up SSL/HTTPS
- Configure firewall rules

---

## 📝 **API Documentation**

### **Endpoints**

#### **GET /** 
- **Purpose:** Main web interface
- **Response:** HTML page

#### **POST /download**
- **Purpose:** Download with duplicate checking
- **Body:** `{"url": "https://example.com/file.pdf"}`
- **Response:** JSON status and message

#### **POST /force-download**
- **Purpose:** Force download (bypass duplicates)
- **Body:** `{"url": "https://example.com/file.pdf"}`
- **Response:** JSON status and message

#### **GET /download-history**
- **Purpose:** Get recent downloads
- **Response:** JSON array of download records

---

## 🗄️ **Database Schema**

### **`download_log` Table**
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK, Auto) | Unique identifier |
| `file_name` | VARCHAR(255) | Original filename |
| `file_size` | BIGINT | File size in bytes |
| `file_hash` | VARCHAR(64) | SHA-256 hash (unique) |
| `download_timestamp` | DATETIME | Download time |
| `file_path` | VARCHAR(255) | Local storage path |

**Indexes:**
- `idx_file_size` on `file_size`
- `idx_file_hash` on `file_hash`

---

## 🚧 **Known Limitations**

- **File Size Limit:** Depends on available disk space
- **Network Timeout:** 60 seconds for large files
- **Single User:** No authentication system
- **Local Storage:** Files stored locally only

---

## 🛡️ **Testing the Application**

### **Test URLs (Safe for Testing)**
```
https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf
https://file-examples.com/storage/fe68c5b6c1d7f82cb15f7a7/2017/10/file_example_JPG_100kB.jpg
```

### **Test Scenarios**
1. **Normal Download:** Use any valid file URL
2. **Duplicate Detection:** Download the same file twice
3. **Force Download:** Use "Download Anyway" option
4. **Error Handling:** Try invalid URLs

---

## 📞 **Support & Contact**

### **Getting Help**
1. **Check Troubleshooting section** above
2. **Verify all prerequisites** are installed
3. **Check console output** for error details
4. **Ensure database connection** is working

### **Success Indicators**
- ✅ Flask app starts without errors
- ✅ "Database connection successful!" message appears
- ✅ Web interface loads at http://localhost:5000
- ✅ Test downloads work properly

---

## 📋 **Quick Reference**

### **Commands Cheat Sheet**
```bash
# Setup
python -m venv ddas_env
ddas_env\Scripts\activate  # Windows
pip install -r requirements.txt

# Run
python app.py

# Access
http://localhost:5000
```

### **File Checklist**
- ✅ `app.py` - Main application
- ✅ `requirements.txt` - Dependencies
- ✅ `templates/index.html` - Web interface
- ✅ `database_setup.sql` - Database schema
- ✅ `downloads/` - Download storage

---

**🎉 Your DDAS application is ready to use! Happy downloading! 🎉**