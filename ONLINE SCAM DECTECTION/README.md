Development run instructions

1) Install dependencies (one-time):

```powershell
python -m pip install -r .\backend\requirements.txt
```

2) Start both servers (frontend and backend):

```powershell
# from project root
.\run_dev.ps1
```

3) Open the app in your browser:

- Frontend: http://localhost:8000/index.html
- Backend health check: http://localhost:5000/api/health

Notes
- The backend already enables CORS. Serving the frontend over `http://` prevents `file://` origin issues.
- If you're opening the UI from another device (e.g., `http://192.168.x.x:8000`), the frontend will still try to call `localhost` by default.
  - In that case, open the UI as:
    `http://<host>:8000/index.html?api=http://<host>:5000`
    (replace `<host>` with the machine running the backend)
- If you still see "Backend: unreachable" in the UI, open DevTools (F12) → Network and inspect the `/api/health` request for status or CORS errors, and paste the error here so I can help.
- If scikit-learn `InconsistentVersionWarning` appears due to a pickle created with an older sklearn, consider retraining the model in this environment (I can add a `/api/train` endpoint to the server if you want).