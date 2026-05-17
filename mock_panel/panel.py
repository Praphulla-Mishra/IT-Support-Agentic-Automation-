from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import uvicorn

app = FastAPI()

# In-memory database
db = {
    "users": []
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang='en'>
<head>
    <meta charset='UTF-8'>
    <meta name='viewport' content='width=device-width, initial-scale=1.0'>
    <title>{title}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #f4f6fb;
            margin: 0;
            padding: 0;
        }}
        .container {{
            max-width: 400px;
            margin: 40px auto;
            background: #fff;
            border-radius: 12px;
            box-shadow: 0 4px 24px rgba(0,0,0,0.08);
            padding: 32px 28px 24px 28px;
        }}
        h1 {{
            text-align: center;
            color: #2d3a4b;
            margin-bottom: 24px;
        }}
        form {{
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}
        input, select {{
            padding: 10px;
            border: 1px solid #d1d5db;
            border-radius: 6px;
            font-size: 1rem;
        }}
        button {{
            background: #2563eb;
            color: #fff;
            border: none;
            border-radius: 6px;
            padding: 10px;
            font-size: 1rem;
            cursor: pointer;
            transition: background 0.2s;
        }}
        button:hover {{
            background: #1e40af;
        }}
        .nav-btns {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 16px;
        }}
        .nav-btns a {{
            flex: 1;
            margin: 0 4px;
        }}
        .success {{
            background: #d1fae5;
            color: #065f46;
            border-radius: 6px;
            padding: 12px;
            margin-bottom: 16px;
            text-align: center;
        }}
        .error {{
            background: #fee2e2;
            color: #991b1b;
            border-radius: 6px;
            padding: 12px;
            margin-bottom: 16px;
            text-align: center;
        }}
        ul#user-list {{
            list-style: none;
            padding: 0;
        }}
        ul#user-list li {{
            background: #f1f5f9;
            margin-bottom: 8px;
            padding: 10px;
            border-radius: 6px;
        }}
        a {{
            text-decoration: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        {content}
    </div>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def login_page():
    content = """
    <form action="/login" method="post">
        <input type="text" id="username" name="username" placeholder="Username" required>
        <input type="password" id="password" name="password" placeholder="Password" required>
        <button type="submit" id="login-btn">Login</button>
    </form>
    """
    return HTML_TEMPLATE.format(title="Login", content=content)

# Add GET /login alias for login page
@app.get("/login", response_class=HTMLResponse)
async def login_page_alias():
    content = """
    <form action="/login" method="post">
        <input type="text" id="username" name="username" placeholder="Username" required>
        <input type="password" id="password" name="password" placeholder="Password" required>
        <button type="submit" id="login-btn">Login</button>
    </form>
    """
    return HTML_TEMPLATE.format(title="Login", content=content)

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    if username == "admin" and password == "admin":
        return RedirectResponse(url="/dashboard", status_code=303)
    content = "<div class='error'>Invalid credentials</div>"
    return HTML_TEMPLATE.format(title="Login", content=content)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    content = """
    <div class='nav-btns'>
        <a href="/create_user" id="nav-create-user"><button type='button'>Create User</button></a>
        <a href="/reset_password" id="nav-reset-password"><button type='button'>Reset Password</button></a>
        <a href="/users" id="nav-view-users"><button type='button'>View Users</button></a>
    </div>
    """
    return HTML_TEMPLATE.format(title="Dashboard", content=content)

@app.get("/create_user", response_class=HTMLResponse)
async def create_user_page():
    content = """
    <form action="/create_user" method="post">
        <input type="email" id="email" name="email" placeholder="Email" required>
        <input type="text" id="name" name="name" placeholder="Name" required>
        <select id="role" name="role">
            <option value="user">User</option>
            <option value="admin">Admin</option>
        </select>
        <button type="submit" id="submit-user-btn">Submit</button>
    </form>
    <a href="/dashboard" id="nav-home">Back to Dashboard</a>
    """
    return HTML_TEMPLATE.format(title="Create User", content=content)

@app.post("/create_user")
async def create_user_action(email: str = Form(...), name: str = Form(""), role: str = Form("user")):
    db["users"].append({"email": email, "name": name, "role": role})
    content = f"<div class='success' id='success-msg'>User {email} created successfully.</div><a href='/dashboard' id='nav-home'>Back to Dashboard</a>"
    return HTML_TEMPLATE.format(title="Success", content=content)

@app.get("/reset_password", response_class=HTMLResponse)
async def reset_password_page():
    content = """
    <form action="/reset_password" method="post">
        <input type="email" id="reset-email" name="email" placeholder="User Email" required>
        <input type="password" id="new-password" name="password" placeholder="New Password" required>
        <button type="submit" id="submit-reset-btn">Reset</button>
    </form>
    <a href="/dashboard" id="nav-home">Back to Dashboard</a>
    """
    return HTML_TEMPLATE.format(title="Reset Password", content=content)

@app.post("/reset_password")
async def reset_password_action(email: str = Form(...), password: str = Form(...)):
    content = f"<div class='success' id='success-msg'>Password for {email} reset successfully.</div><a href='/dashboard' id='nav-home'>Back to Dashboard</a>"
    return HTML_TEMPLATE.format(title="Success", content=content)

@app.get("/users", response_class=HTMLResponse)
async def view_users():
    items = "".join([f"<li>{u['email']} <span style='color:#64748b'>({u['role']})</span></li>" for u in db["users"]])
    content = f"<ul id='user-list'>{items}</ul><a href='/dashboard' id='nav-home'>Back to Dashboard</a>"
    return HTML_TEMPLATE.format(title="Users", content=content)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)