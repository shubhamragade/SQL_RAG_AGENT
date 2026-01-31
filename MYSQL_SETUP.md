# MySQL Setup Guide for Windows

## Option 1: Install MySQL Server Locally (Recommended for MVP)

### Download and Install

1. **Download MySQL Installer** from: https://dev.mysql.com/downloads/installer/
   - Choose the **Windows (x86, 32-bit), MSI Installer**.

2. **Run the Installer**
   - Choose **"Developer Default"** or **"Server only"**.
   - **Important**: During configuration, set a **Root Password** (e.g., `Shubham@123` or your own).
   - Keep the default port: **3306**.
   - Create a user account if desired, or just use `root`.

3. **Verify Installation**
   Open Command Prompt or PowerShell:
   ```powershell
   # Connect to MySQL
   mysql -u root -p
   # Enter your password when prompted
   ```

### Create Database and Load Sample Data

1. **Run the Setup Script**
   You can use the provided Python script to set up the database and schema automatically.

   ```powershell
   cd Backend
   
   # Make sure virtual env is active
   venv\Scripts\activate
   
   # Run the setup script
   python setup_database.py
   ```

2. **Verify Data Loaded**
   Using `mysql` CLI:
   ```sql
   USE ai_tooling;
   SHOW TABLES;
   SELECT COUNT(*) FROM users;
   ```

## Option 2: Use Docker (Alternative)

If you prefer Docker:

```powershell
# Run MySQL container
docker run --name ai-tooling-mysql `
  -e MYSQL_ROOT_PASSWORD=Shubham@123 `
  -e MYSQL_DATABASE=ai_tooling `
  -p 3306:3306 `
  -d mysql:8.0

# Load schema (requires mysql client locally or use docker exec)
# Using python script is easiest if environment is set up:
python setup_database.py
```

## Troubleshooting

### "mysql: command not found"
- Add MySQL bin directory to your PATH (usually `C:\Program Files\MySQL\MySQL Server 8.0\bin`).

### "Access denied"
- Check that your password matches what is in `.env` (or `app/config.py`).
- Default configured password in code: `Shubham@123`.

### "Can't connect to MySQL server"
- Ensure the MySQL service is running (`services.msc` -> MySQL80).
- Check port 3306 is open.
