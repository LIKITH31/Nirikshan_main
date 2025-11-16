# 🚀 How to Run Nirikshan - Complete Guide

## 🎯 **3 Ways to Start the System**

### **Method 1: Automatic Startup (Recommended)**

**Double-click** one of these files:
- `START_NIRIKSHAN.bat` (Windows Batch)
- `START_NIRIKSHAN.ps1` (PowerShell - may need to enable scripts)

This will automatically:
1. Install dependencies
2. Start backend server
3. Setup database
4. Start frontend server
5. Open both applications in your browser

---

### **Method 2: Manual Step-by-Step**

#### **Step 1: Start Backend**
```bash
# Open Terminal/PowerShell in project folder
cd Nirikshan-main-fl/backend

# Install dependencies (first time only)
pip install -r requirements.txt

# Start backend server
uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
```
**✅ Backend will be available at: http://localhost:8000**

#### **Step 2: Start Frontend (New Terminal)**
```bash
# Open NEW Terminal/PowerShell window
cd Nirikshan-main-fl/frontend

# Install dependencies (first time only)
npm install

# Setup database (first time only)
npx prisma generate
npx prisma db push

# Start frontend server
npm run dev
```
**✅ Frontend will be available at: http://localhost:3001**

---

### **Method 3: Using IDE (VS Code/Other)**

#### **Terminal 1 (Backend):**
```bash
cd backend
uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
```

#### **Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

---

## 🌐 **Access Your System**

Once both servers are running:

### **🎯 Main Applications:**
- **Frontend Web App**: http://localhost:3001
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### **🔧 System Features:**
- ✅ **Real-time accident detection** with YOLOv11
- ✅ **AI severity analysis** (MINOR/MAJOR/CRITICAL)
- ✅ **Enhanced feature extraction** (deformation + speed)
- ✅ **Training system** for your datasets
- ✅ **WebSocket real-time updates**
- ✅ **Modern web interface**

---

## 🛠️ **Troubleshooting**

### **Common Issues & Solutions:**

#### **Issue 1: Port Already in Use**
```bash
# If port 8000 is busy, use different port:
uvicorn app.app:app --host 0.0.0.0 --port 8001 --reload

# If port 3001 is busy, frontend will auto-switch to 3002
```

#### **Issue 2: Database Errors**
```bash
cd frontend
npx prisma db push --force-reset --accept-data-loss
```

#### **Issue 3: Missing Dependencies**
```bash
# Backend:
cd backend
pip install -r requirements.txt

# Frontend:
cd frontend
npm install --force
```

#### **Issue 4: Environment Variables**
Make sure `.env.local` exists in frontend folder with:
```env
DATABASE_URL="file:./dev.db"
NEXTAUTH_SECRET="nirikshan-secret-key-12345-production-ready"
NEXTAUTH_URL="http://localhost:3001"
NEXT_PUBLIC_API_URL="http://localhost:8000"
```

---

## 🎯 **Quick Test**

### **Test Backend:**
1. Open: http://localhost:8000
2. Should see: `{"status":"running","service":"Nirikshan - Accident Detection API"}`

### **Test Frontend:**
1. Open: http://localhost:3001
2. Should see: Nirikshan web interface

### **Test API:**
1. Open: http://localhost:8000/docs
2. Should see: Interactive API documentation

---

## 🚀 **System Status Indicators**

### **✅ Everything Working:**
- Backend shows: `INFO: Uvicorn running on http://0.0.0.0:8000`
- Frontend shows: `✓ Ready in X.Xs`
- Both URLs load without errors

### **❌ Common Error Messages:**
- `Port already in use` → Use different port
- `Module not found` → Install dependencies
- `Database error` → Reset database
- `Environment variable not found` → Check .env.local

---

## 🎉 **Success Checklist**

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:3001
- [ ] No error messages in terminals
- [ ] Both applications load in browser
- [ ] API documentation accessible
- [ ] Database initialized (dev.db file exists)

**When all items are checked, your enhanced Nirikshan system with AI-powered accident severity analysis is fully operational!** 🎯

---

## 📞 **Need Help?**

1. **Check terminal outputs** for error messages
2. **Verify all dependencies** are installed
3. **Ensure ports 8000 and 3001** are available
4. **Check .env.local file** exists and is correct
5. **Try the automatic startup scripts** first

**Your system includes comprehensive error handling and fallback mechanisms, so it should work smoothly once properly started!**
