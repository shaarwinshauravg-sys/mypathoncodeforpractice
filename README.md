# Azure Python Starter

A tiny dependency-light Python WSGI app with a responsive greeting form and `/health` endpoint.

## Run locally on Windows (PowerShell)

Gunicorn is intended for Unix-like systems, so use Waitress for a local Windows test:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install waitress
waitress-serve --listen=127.0.0.1:8000 app:app
```

Open http://127.0.0.1:8000. Azure installs the production server from `requirements.txt` during deployment.

## Deploy to Azure App Service (Linux)

1. In Azure Portal, create **App Service** → **Web App**.
2. Choose **Code**, **Linux**, and Python **3.14** (or the newest supported Python 3.x runtime available in your region).
3. Deploy this project folder using Visual Studio Code's Azure App Service extension, GitHub Actions, or ZIP deployment.
4. In **Settings → Configuration → General settings → Startup Command**, enter:

   ```text
   gunicorn --bind=0.0.0.0:8000 --workers=2 --threads=4 --timeout=60 app:app
   ```

   The same command is saved in `startup.txt` for reference.
5. Save, restart the app, and open its **Default domain**. Test `/health` as well.

Azure's Python App Service documentation describes the Flask defaults and custom startup commands. This project is plain WSGI, so set the startup command explicitly.

## Security notes

- No Flask or other application framework; only Gunicorn is installed as the production WSGI server.
- User input is length-limited and HTML-escaped before display.
- Adds basic browser security headers and does not use cookies, sessions, a database, or external scripts.
- Keep the App Service runtime and operating system patched. Re-scan dependencies before each release; no dependency pin or code sample can guarantee zero CVEs.
- Gunicorn is pinned to 27.0.1, rather than older 23.x releases. Re-check the current package advisories before deployment.

