"""Single-user local demo server. Run python -m ops_agent and open the printed address."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sys
from .ollama import MODEL
from .agent import TITLE, SUBTITLE, EXAMPLES, run

PORT=int(sys.argv[1]) if len(sys.argv)>1 else 8040
URL=f"http://127.0.0.1:{PORT}"


class Handler(BaseHTTPRequestHandler):
    def reply(self,data,status=200,mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data.encode())

    def do_GET(self):
        if self.path=="/":
            return self.reply((Path(__file__).parent / "web" / "index.html").read_text(encoding="utf-8-sig"),mime="text/html")
        if self.path=="/info":
            return self.reply(json.dumps([TITLE,SUBTITLE,EXAMPLES,MODEL]))
        self.send_error(404)

    def do_POST(self):
        if self.path!="/ask" or self.headers.get("Origin")!=URL or self.headers.get("Host")!=URL[7:]:
            return self.send_error(403)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=8192:
                raise ValueError("Tamanho inválido")
            data=json.loads(self.rfile.read(n))
            question=data["text"].strip()
            if not 1<=len(question)<=600:
                raise ValueError("Digite uma pergunta de até 600 caracteres.")
            live=data.get("live") is True
            result=run(question,live)
            result["mode"]=MODEL if live else "Demonstração sem LLM"
            self.reply(json.dumps(result,ensure_ascii=False))
        except (RuntimeError,ValueError,KeyError,TypeError,AttributeError) as error:
            self.reply(json.dumps({"error":str(error)}),400)


if __name__=="__main__":
    print("Abra",URL,flush=True)
    ThreadingHTTPServer(("127.0.0.1",PORT),Handler).serve_forever()
