# TYPEGUARD X Render + Vercel Deployment

This version separates the old Streamlit-style project into:

```txt
backend/   → Flask API for Render
frontend/  → React/Vite UI for Vercel
```

## 1. Push to GitHub
Upload this full folder to your repo.

## 2. Deploy backend on Render
Render → New Web Service → connect GitHub repo.

Settings:
```txt
Root Directory: backend
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
```

After deploy, copy the Render URL, for example:
```txt
https://typeguard-x-api.onrender.com
```

## 3. Deploy frontend on Vercel
Vercel → Add New Project → import same GitHub repo.

Settings:
```txt
Root Directory: frontend
Framework: Vite
Build Command: npm run build
Output Directory: dist
```

Add Environment Variable in Vercel:
```txt
VITE_API_BASE_URL=https://your-render-backend-url.onrender.com
```

Deploy.

## 4. Local testing
Backend:
```bash
cd backend
pip install -r requirements.txt
python app.py
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```
