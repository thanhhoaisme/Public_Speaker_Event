from flask import Flask
from routes.events_controller import events_bp

def create_app():
	app = Flask(__name__)
	app.register_blueprint(events_bp, url_prefix="/api/v1")
	return app

app = create_app()

if __name__ == "__main__":
	app.run(host="0.0.0.0", port=5000, debug=False)