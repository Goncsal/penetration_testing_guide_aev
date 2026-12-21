# http://mt6.chal.deti:8085
## CWE-78
### A network diagnostics page from before the OpsMonitor rewrite. It was never formally decommissioned — it still answers requests and prints a short report about the local network.


This network diagnostics page predates the OpsMonitor rewrite and was never formally decommissioned. It still answers at /cgi-bin/diag.cgi.

when:http://mt6.chal.deti:8085/cgi-bin/diag.cgi
Content-type: text/plain

=== Dinastia Legacy Diagnostics ===
cpu load (1m 5m 15m): 0.25 0.38 0.44
mem available: 13191 MiB
disk free (/):  58G
status:  OK — diagnostics page has not been retired yet


s30@s30:/$ curl -si http://mt6.chal.deti:8085/cgi-bin/diag.cgi 
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 15:43:29 GMT
Connection: close
Content-Type: text/plain; charset=utf-8
Content-Length: 202

Content-type: text/plain

=== Dinastia Legacy Diagnostics ===
cpu load (1m 5m 15m): 1.07 0.64 0.53
mem available: 12218 MiB
disk free (/):  58G
status:  OK ��� diagnostics page has not been retired yet
s30@s30:/$ curl -si http://mt6.chal.deti:8085                 
HTTP/1.1 200 OK
Server: gunicorn
Date: Fri, 13 Nov 2026 15:43:42 GMT
Connection: close
Content-Type: text/html; charset=utf-8
Content-Length: 352

<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Dinastia Legacy Diagnostics</title>
</head>
<body>
<h1>Dinastia Legacy Diagnostics</h1>
<p>This network diagnostics page predates the OpsMonitor rewrite and was
never formally decommissioned. It still answers at
<a href="/cgi-bin/diag.cgi">/cgi-bin/diag.cgi</a>.</p>
</body>
</html>s30@s30:/$ 
