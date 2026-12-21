# http://mt9.chal.deti:8088
## CWE-22, CWE-73
### IT replaced the old file share with a web viewer for internal reports, policies and memos. Documents are opened by name.

s30@s30:~$ curl -si http://mt9.chal.deti:8088/ 
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 16:01:34 GMT
Connection: close
Content-Type: text/html; charset=utf-8
Content-Length: 2647

<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dinastia Document Viewer</title>
<link rel="stylesheet" href="/static/theme.css">
<link rel="icon" href="/static/favicon.svg">
</head>
<body>
<header class="topbar">
  <a class="brand" href="/"><span class="brand-mark">DV</span> Dinastia <em>Document Viewer</em></a>
  <span class="topbar-clock" id="utc-clock" aria-hidden="true"></span>
</header>
<nav class="sidebar">
  <a href="/" class="active">All documents</a>
  
  <a href="/#memos">Memos</a>
  
  <a href="/#policies">Policies</a>
  
  <a href="/#reports">Reports</a>
  
  <div class="sidebar-footer"><span class="sidebar-user">Internal use only</span></div>
</nav>
<main class="content">

<p class="eyebrow">internal documents</p>
<h1>Document <em>viewer</em></h1>
<p style="max-width:60ch">Reports, policies and memos that used to live on the old file
share. Pick a document to open it.</p>

<div class="card" id="memos">
  <p class="eyebrow">memos</p>
  <table class="table">
    <thead><tr><th>document</th></tr></thead>
    <tbody>
      
      <tr><td><a href="/view?file=memos/2026-10-holiday-rota.txt">memos/2026-10-holiday-rota.txt</a></td></tr>
      
      <tr><td><a href="/view?file=memos/2026-11-viewer-migration.txt">memos/2026-11-viewer-migration.txt</a></td></tr>
      
    </tbody>
  </table>
</div>

<div class="card" id="policies">
  <p class="eyebrow">policies</p>
  <table class="table">
    <thead><tr><th>document</th></tr></thead>
    <tbody>
      
      <tr><td><a href="/view?file=policies/acceptable-use.txt">policies/acceptable-use.txt</a></td></tr>
      
      <tr><td><a href="/view?file=policies/records-retention.txt">policies/records-retention.txt</a></td></tr>
      
      <tr><td><a href="/view?file=policies/visitor-access.txt">policies/visitor-access.txt</a></td></tr>
      
    </tbody>
  </table>
</div>

<div class="card" id="reports">
  <p class="eyebrow">reports</p>
  <table class="table">
    <thead><tr><th>document</th></tr></thead>
    <tbody>
      
      <tr><td><a href="/view?file=reports/q1-logistics-summary.txt">reports/q1-logistics-summary.txt</a></td></tr>
      
      <tr><td><a href="/view?file=reports/q2-logistics-summary.txt">reports/q2-logistics-summary.txt</a></td></tr>
      
      <tr><td><a href="/view?file=reports/q3-fleet-maintenance.txt">reports/q3-fleet-maintenance.txt</a></td></tr>
      
      <tr><td><a href="/view?file=reports/warehouse-utilisation.csv">reports/warehouse-utilisation.csv</a></td></tr>
      
    </tbody>
  </table>
</div>


</main>
</body>
