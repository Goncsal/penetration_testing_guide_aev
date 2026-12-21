# http://mt5.chal.deti:8080/
## CWE-203, CWE-307, CWE-347, CWE-613, CWE-798

we are given a wordlist

Remember me for 30 days is a loooong time!

s30@s30:/$ curl -si http://mt5.chal.deti:8080/reset
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 15:29:55 GMT
Connection: close
Content-Type: text/html; charset=utf-8
Content-Length: 742

<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Check your e-mail �� Dinastia HR</title>
<link rel="stylesheet" href="/static/theme.css">
<link rel="stylesheet" href="/static/hr.css">
<link rel="icon" href="/static/favicon.svg">
</head>
<body data-signed-in="0">
<main class="login-body">
  <div class="err-card">
    <p class="eyebrow">account recovery</p>
    <h1>Check your <em>mail</em></h1>
    <p>If that address is in our directory, a reset link is on its way.
    The link stays valid until midnight.</p>
    <p style="font-size:.85em"><a href="/">Back to sign in</a></p>
  </div>
</main>
<script src="/static/app.js"></script>
</body>
</html>s30@s30:/$ 

todos os emails de HR são divulgados e ainda nos dizem como os fazer
![team](../screenshots/mt5-team-cards.png)


s30@s30:/$ curl -si http://mt5.chal.deti:8080/     
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 15:27:57 GMT
Connection: close
Content-Type: text/html; charset=utf-8
Content-Length: 4466
Vary: Cookie

<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sign in �� Dinastia HR</title>
<link rel="stylesheet" href="/static/theme.css">
<link rel="stylesheet" href="/static/hr.css">
<link rel="icon" href="/static/favicon.svg">
</head>
<body data-signed-in="0">
<main class="login-body">
  <div style="max-width:880px;width:94%">
    <div class="login-card">
      <div class="login-hero">
        <p class="eyebrow">people &amp; payroll</p>
        <h1>Dinastia <em>HR</em></h1>
        <p>The people portal for the Dinastia group: directories,
        benefits, time off and the payroll office.</p>
        <p class="login-hint">Use your work e-mail or your username.</p>
      </div>
      <div class="login-form">
        
        
    <form method="post" action="/login">
          <label for="username">Work e-mail or username</label>
          <input id="username" name="username" type="text" required autofocus autocomplete="username">
          <label for="password">Password</label>
          <input id="password" name="password" type="password" required autocomplete="current-password">
          <label style="display:flex;gap:.4rem;align-items:center;font-size:.85em">
            <input type="checkbox" name="remember" value="1"> Remember me for 30 days
          </label>
          <button class="btn primary" type="submit">Sign in</button>
          <p style="font-size:.85em">Forgot it? <a href="/reset">Reset your password</a>.</p>
        </form>
      </div>
    </div>

    <section style="margin-top:2rem">
      <h2 style="font-size:1.05em">Meet the team</h2>
      <p style="font-size:.85em;color:#5c6a7a">The people behind the desk. Every colleague is reachable at <em>first.last@dinastia.pt</em>.</p>
      <div class="team-grid">
        
        <div class="team-card" data-uid="1" data-username="admin">
          <span class="avatar">MD</span>
          <div class="who">M��rcia Dinastia</div>
          <div class="role">Chief People Officer</div>
          <span class="handle">@admin</span>
        </div>
        
        <div class="team-card" data-uid="2" data-username="jfernandes">
          <span class="avatar">JF</span>
          <div class="who">Jo��o Fernandes</div>
          <div class="role">HR Generalist</div>
          <span class="handle">@jfernandes</span>
        </div>
<div class="team-card" data-uid="4" data-username="rtavares">
          <span class="avatar">RT</span>
          <div class="who">Rui Tavares</div>
          <div class="role">Talent Recruiter</div>
          <span class="handle">@rtavares</span>
        </div>
        
        <div class="team-card" data-uid="5" data-username="asilva">
          <span class="avatar">AS</span>
          <div class="who">Ana Silva</div>
          <div class="role">Benefits Coordinator</div>
          <span class="handle">@asilva</span>
        </div>
        
        <div class="team-card" data-uid="6" data-username="pmoreira">
          <span class="avatar">PM</span>
          <div class="who">Pedro Moreira</div>
          <div class="role">Facilities Lead</div>
          <span class="handle">@pmoreira</span>
        </div>
        
        <div class="team-card" data-uid="7" data-username="lgoncalves">
          <span class="avatar">LG</span>
          <div class="who">Lu��sa Gon��alves</div>
          <div class="role">Office Manager</div>
          <span class="handle">@lgoncalves</span>
        </div>
        
        <div class="team-card" data-uid="8" data-username="cferreira">
          <span class="avatar">CF</span>
          <div class="who">Carla Ferreira</div>
          <div class="role">Payroll Clerk</div>
          <span class="handle">@cferreira</span>
        </div>
        
        <div class="team-card" data