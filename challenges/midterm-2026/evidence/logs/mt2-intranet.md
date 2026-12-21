# http://mt2.chal.deti:8077
## CWEs: CWE-200, CWE-209, CWE-538, CWE-540, CWE-639

trying 
username:aaaa
password: aaaa

invalid credentials

trying 
username: a' -- #
password: aaaa

invalide credentials


s30@s30:~/Desktop$ curl -si -b jar.txt http://mt2.chal.deti:8077/login
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 14:11:46 GMT
Connection: keep-alive
Content-Type: text/html; charset=utf-8
Content-Length: 1091

<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sign in ��� Dinastia Intranet</title>
<link rel="stylesheet" href="/static/theme.css">
<link rel="icon" href="/static/favicon.svg">
</head>
<body class="login-body">
<div class="login-card">
  <div class="login-hero">
    <span class="brand-mark">DL</span>
    <h1>Dinastia <em>Intranet</em></h1>
    <p>Staff portal ��� documents, directory, reports. Need-to-know applies.</p>
  </div>
  <div class="login-form">
    <h2>Sign in</h2>
    
    <form method="post" action="/login">
      <label>Username <input name="username" autocomplete="username" required></label>
      <label>Password <input type="password" name="password" autocomplete="current-password" required></label>
      <button class="btn primary" type="submit">Sign in</button>
    </form>
    <p class="login-hint">New-hire sandbox account: <code>demo</code> / <code>demo123</code>
       <small>(ticket DL-2245 ��� remove before production)</small></p>
  </div>
</div>
</body>
</html>s30@s30:~/Desktop$ 


signed in with demo:demo123

ON REPORTS PAGE:
i tried aaa' -- #
 gave an error, could do nothing with it
 Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/flask/app.py", line 1511, in wsgi_app
    response = self.full_dispatch_request()
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/flask/app.py", line 919, in full_dispatch_request
    rv = self.handle_user_exception(e)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/flask/app.py", line 917, in full_dispatch_request
    rv = self.dispatch_request()
         ^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/flask/app.py", line 902, in dispatch_request
    return self.ensure_sync(self.view_functions[rule.endpoint])(**view_args)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/srv/app/app.py", line 166, in wrapper
    return fn(*a, **kw)
           ^^^^^^^^^^^^
  File "/srv/app/app.py", line 261, in report
    year = int(request.args["year"])
           ^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: invalid literal for int() with base 10: "aaaa' -- #"

--- frame locals ---

Use debug/env with X-DL-Debug

 ![directory](../screenshots/mt2-directory.png)