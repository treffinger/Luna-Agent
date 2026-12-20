from flask import Response, current_app
from flask.views import MethodView


class ServiceWorkerView(MethodView):
    def get(self) -> Response:
        response = current_app.send_static_file("sw.js")
        response.headers["Cache-Control"] = "no-cache"
        response.headers["Service-Worker-Allowed"] = "/"
        return response
