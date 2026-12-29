"""Small dependency-light WSGI app for Azure App Service."""
from html import escape
from urllib.parse import parse_qs

MAX_BODY_BYTES = 4096

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="A small Python web app hosted on Azure.">
  <title>Azure Python Starter</title>
  <style>
    :root { color-scheme: light; font-family: system-ui, sans-serif; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; display: grid; place-items: center;
           padding: 24px; background: #f2f6fc; color: #172033; }
    main { width: min(100%, 560px); padding: 36px; background: white;
           border: 1px solid #dce5f1; border-radius: 18px;
           box-shadow: 0 12px 35px #19365b14; }
    .tag { color: #0756b3; font-weight: 700; font-size: .85rem; }
    h1 { margin: 12px 0; font-size: clamp(1.8rem, 5vw, 2.5rem); }
    p { line-height: 1.6; color: #526078; }
    label { display: block; margin: 22px 0 8px; font-weight: 600; }
    input { width: 100%; padding: 13px; border: 1px solid #aebbd0;
            border-radius: 9px; font: inherit; }
    input:focus { outline: 3px solid #b8d7ff; border-color: #1769c2; }
    button { margin-top: 14px; padding: 12px 18px; border: 0;
             border-radius: 9px; background: #0756b3; color: white;
             font: inherit; font-weight: 700; cursor: pointer; }
    button:hover { background: #06458f; }
    .result { margin-top: 22px; padding: 14px; background: #edf7ef;
              border-radius: 9px; color: #185b2b; }
    footer { margin-top: 28px; font-size: .82rem; color: #748198; }
  </style>
</head>
<body>
  <main>
    <div class="tag">PYTHON · AZURE APP SERVICE</div>
    <h1>Welcome to your web app for practice purpose</h1>
    <p>This is a small Python application. Enter your name below to try it.</p>
    <form method="post" action="/">
      <label for="name">Your name</label>
      <input id="name" name="name" type="text" maxlength="60"
             placeholder="e.g. Alex" autocomplete="name" required>
      <button type="submit">Say hello</button>
    </form>
    {result}
    <footer>Built with Python · Ready for Azure App Service</footer>
  </main>
</body>
</html>"""


def response(start_response, status, body, content_type="text/html; charset=utf-8"):
    payload = body.encode("utf-8")
    headers = [
        ("Content-Type", content_type),
        ("Content-Length", str(len(payload))),
        ("X-Content-Type-Options", "nosniff"),
        ("X-Frame-Options", "DENY"),
        ("Referrer-Policy", "strict-origin-when-cross-origin"),
        ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"),
        ("Cache-Control", "no-store"),
    ]
    start_response(status, headers)
    return [payload]


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/")

    if path == "/health":
        return response(start_response, "200 OK", '{"status":"ok"}', "application/json; charset=utf-8")

    if path != "/":
        return response(start_response, "404 Not Found", "<!doctype html><title>Not found</title><h1>Page not found</h1>")

    result = ""
    if method == "POST":
        try:
            length = int(environ.get("CONTENT_LENGTH") or "0")
        except ValueError:
            length = -1
        if length < 0 or length > MAX_BODY_BYTES:
            return response(start_response, "400 Bad Request", "<!doctype html><title>Bad request</title><h1>Invalid form submission</h1>")
        raw = environ["wsgi.input"].read(length)
        fields = parse_qs(raw.decode("utf-8", errors="replace"), keep_blank_values=True)
        name = fields.get("name", [""])[0].strip()[:60]
        if name:
            result = f'<div class="result" role="status">Hello, {escape(name)}! Your Python app is working.</div>'
        else:
            result = '<div class="result" role="status">Please enter your name.</div>'
    elif method != "GET":
        return response(start_response, "405 Method Not Allowed", "<!doctype html><title>Method not allowed</title><h1>Method not allowed</h1>")

    return response(start_response, "200 OK", PAGE.replace("{result}", result))
