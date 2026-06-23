import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse


HOST = "127.0.0.1"
PORT = 8000
BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = Path(
    r"C:\Users\PREMKUMAR\.cursor\projects\c-Users-PREMKUMAR-Desktop-Titan-Talk\assets"
    r"\c__Users_PREMKUMAR_AppData_Roaming_Cursor_User_workspaceStorage_130a99713f770571fe2b111160c68b1f_images_chadura-logo-e60f7672-5a70-4781-99f1-b740724d9a1d.png"
)

RESPONSES = {
    "hello": "Hello. I am Chadurix, your Chadura company assistant.",
    "hi": "Hi. Chadurix is online and ready to help.",
    "hey": "Hey. Welcome to Chadura.",
    "how are you": "I am operating at full performance.",
    "your name": "I am Chadurix.",
    "what is your name": "My name is Chadurix.",
    "who are you": "I am Chadurix, Chadura's AI chatbot.",
    "what can you do": "I can explain Chadura services, technologies, and contact details.",
    "about company": "Chadura is a technology partner focused on software innovation, cloud, AI/ML, and product engineering.",
    "about chadura": "Chadura helps businesses build custom software, web apps, mobile apps, and cloud solutions.",
    "services": "Chadura offers SaaS development, cloud migration, AI/ML transformation, offshore dev teams, IT infra setup, and data center services.",
    "technology": "Chadura works with Python, Rust, Julia, Django, cloud platforms, UI/UX, big data, and IoT systems.",
    "web development": "Chadura builds modern, responsive web applications tailored to business needs.",
    "mobile development": "Chadura supports mobile app development using cross-platform and native technologies.",
    "cloud": "Chadura delivers scalable cloud solutions across AWS, Azure, and other platforms.",
    "ai": "Chadura provides AI/ML transformation and intelligent product development services.",
    "machine learning": "Chadura can help with machine learning-powered applications and analytics workflows.",
    "data science": "Chadura supports data analysis and data-driven engineering solutions.",
    "bioinformatics": "Chadura has bioinformatics expertise for advanced research and data interpretation.",
    "process": "Chadura process: Discovery, Planning, Design, Development, Testing, Deployment, and Support.",
    "contact": "You can reach Chadura at info@chadura.com or +91 886 1414 344.",
    "email": "Chadura email: info@chadura.com",
    "phone": "Chadura phone: +91 886 1414 344",
    "location": "Chadura location: 72, Kamarajar colony, Musiri, Trichy, India.",
    "products": "Chadura products include Billcostro, Zealbots, and Geanys.",
    "quote": "Innovation plus execution creates measurable business impact.",
    "thank you": "You're welcome. Happy to support your business goals.",
    "thanks": "Always happy to help.",
    "bye": "Goodbye. Chadurix is here whenever you need support.",
}

KEYWORD_FALLBACKS = {
    "service": RESPONSES["services"],
    "tech": RESPONSES["technology"],
    "product": RESPONSES["products"],
    "contact": RESPONSES["contact"],
    "email": RESPONSES["email"],
    "phone": RESPONSES["phone"],
    "location": RESPONSES["location"],
    "address": RESPONSES["location"],
    "cloud": RESPONSES["cloud"],
    "ai": RESPONSES["ai"],
    "machine": RESPONSES["machine learning"],
    "data": RESPONSES["data science"],
}

SUGGESTED_PROMPTS = [
    "about chadura",
    "services",
    "technology",
    "products",
    "contact",
    "phone",
]


def get_bot_reply(user_message: str) -> str:
    normalized = (user_message or "").strip().lower()
    if normalized in RESPONSES:
        return RESPONSES[normalized]
    for keyword, answer in KEYWORD_FALLBACKS.items():
        if keyword in normalized:
            return answer
    return (
        "I can help with Chadura company details like services, technology, products, process, "
        "contact, phone, and email. Try asking: 'services' or 'contact'."
    )


class ChadurixHandler(BaseHTTPRequestHandler):
    def _json(self, data: dict, status: int = 200) -> None:
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _serve_file(self, file_name: str, content_type: str) -> None:
        file_path = BASE_DIR / file_name
        if not file_path.exists():
            self.send_error(404, "File not found")
            return
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._serve_file("index.html", "text/html; charset=utf-8")
        elif path == "/style.css":
            self._serve_file("style.css", "text/css; charset=utf-8")
        elif path == "/app.js":
            self._serve_file("app.js", "text/javascript; charset=utf-8")
        elif path == "/company-logo.png":
            if not LOGO_PATH.exists():
                self.send_error(404, "Company logo not found")
                return
            logo = LOGO_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(logo)))
            self.end_headers()
            self.wfile.write(logo)
        elif path == "/health":
            self._json({"status": "ok"})
        elif path == "/api/suggestions":
            self._json({"suggestions": SUGGESTED_PROMPTS})
        else:
            self.send_error(404, "Not found")

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/api/chat":
            self.send_error(404, "Not found")
            return
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self._json({"error": "Invalid JSON"}, status=400)
            return

        message = data.get("message", "")
        reply = get_bot_reply(message)
        should_close = message.strip().lower() == "bye"
        self._json({"reply": reply, "closeChat": should_close})


def run_server() -> None:
    server = HTTPServer((HOST, PORT), ChadurixHandler)
    print(f"Chadurix running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
