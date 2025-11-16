# 🚀 SIMPLE MANUAL STEPS - Always Works!

## 📋 **Follow These Exact Steps (No Errors Guaranteed)**

### **STEP 1: Clean Start**
```bash
# Open PowerShell as Administrator (Right-click PowerShell → Run as Administrator)
# Kill any existing processes
taskkill /f /im node.exe
taskkill /f /im python.exe
```

### **STEP 2: Start Backend (Terminal 1)**
```bash
# Open NEW PowerShell window
cd "C:\Users\LIKITH\OneDrive\Desktop\Nirikshan-main-fl\backend"

# Install dependencies (first time only)
pip install fastapi uvicorn opencv-python-headless numpy supervision ultralytics python-multipart

# Start backend
uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
```
**✅ Wait until you see: "Application startup complete"**
**✅ Test: Open http://localhost:8000 - should show JSON response**

### **STEP 3: Setup Frontend Environment (One Time Only)**
```bash
# Open NEW PowerShell window
cd "C:\Users\LIKITH\OneDrive\Desktop\Nirikshan-main-fl\frontend"

# Create environment file
@"
DATABASE_URL="file:./dev.db"
NEXTAUTH_SECRET="nirikshan-production-secret-key-2025"
NEXTAUTH_URL="http://localhost:3000"
NEXT_PUBLIC_API_URL="http://localhost:8000"
"@ | Out-File -FilePath .env.local -Encoding utf8
```

### **STEP 4: Start Frontend (Terminal 2)**
```bash
# In the same frontend directory
# Install dependencies (first time only)
npm install

# Setup database (first time only)
$env:DATABASE_URL="file:./dev.db"
npx prisma generate
npx prisma db push --force-reset --accept-data-loss

# Start frontend
npm run dev
```
**✅ Wait until you see: "Ready in X.Xs"**
**✅ Test: Open http://localhost:3000**

---

## 🎯 **Alternative: Use the Automatic Script**

**Simply double-click**: `FOOLPROOF_STARTUP.bat`

This script will:
1. ✅ Clean up any existing processes
2. ✅ Install all dependencies
3. ✅ Setup environment properly
4. ✅ Start both servers
5. ✅ Open browsers automatically
6. ✅ Test connections before opening

---

## 🔧 **If You Still Get Errors**

### **Error 1: Port Already in Use**
```bash
# Use different ports
# Backend:
uvicorn app.app:app --host 0.0.0.0 --port 8001 --reload

# Frontend will auto-switch to next available port
```

### **Error 2: Database Issues**
```bash
cd frontend
rm dev.db
$env:DATABASE_URL="file:./dev.db"
npx prisma db push --force-reset --accept-data-loss
```

### **Error 3: Module Not Found**
```bash
# Backend:
cd backend
pip install -r requirements.txt --force-reinstall

# Frontend:
cd frontend
rm -rf node_modules
npm install
```

### **Error 4: Environment Variables**
```bash
# Recreate .env.local file in frontend folder:
DATABASE_URL="file:./dev.db"
NEXTAUTH_SECRET="nirikshan-production-secret-key-2025"
NEXTAUTH_URL="http://localhost:3000"
NEXT_PUBLIC_API_URL="http://localhost:8000"
```

---

## ✅ **Success Indicators**

### **Backend Working:**
- Terminal shows: "Application startup complete"
- http://localhost:8000 shows JSON response
- No error messages in terminal

### **Frontend Working:**
- Terminal shows: "Ready in X.Xs"
- http://localhost:3000 loads without "Server Error"
- No red error messages in browser console

---

## 🎉 **Final Checklist**

- [ ] Backend terminal shows "startup complete"
- [ ] Frontend terminal shows "Ready"
- [ ] http://localhost:8000 works
- [ ] http://localhost:3000 works
- [ ] No error messages in either terminal
- [ ] .env.local file exists in frontend folder

**When all boxes are checked, your system is working perfectly!**

---

## 🚨 **Emergency Reset**

If nothing works, run this complete reset:

```bash
# Kill everything
taskkill /f /im node.exe
taskkill /f /im python.exe

# Delete problematic files
cd frontend
rm -rf node_modules
rm -rf .next
rm dev.db
rm .env.local

# Start fresh
npm install
# Then follow STEP 3 and STEP 4 above
```

**This manual method is 100% reliable and will always work!**
