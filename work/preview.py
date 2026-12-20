from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import socket
socket.getfqdn=lambda x:'localhost'
class View(BaseHTTPRequestHandler):
 def do_GET(self):
  content=next(Path("outputs").glob("*.html")).read_text(encoding="utf-8")
  if self.path=='/phone':
   content='<body style="background:#eee"><iframe src="/" width="390" height="826" style="border:0;background:white"></iframe></body>'
  if self.path=='/paper':
   content=content.replace('@media print{','@media screen{').replace('</style>','body{width:178mm}.page{border-bottom:1px solid black;margin:0 0 6mm;min-height:267mm;background:linear-gradient(white 267mm, #ff9988 267mm)}</style>')
  if self.path not in ['/','/paper','/phone']:self.send_error(404);return
  content=content.encode()
  self.send_response(200)
  self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(content)));self.end_headers();self.wfile.write(content)
HTTPServer(('127.0.0.1',8766),View).serve_forever()
