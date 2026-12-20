from flask import Response, current_app
from flask.views import MethodView


class IndexView(MethodView):
    def get(self) -> Response:
        response = current_app.send_static_file("index.html")
        response.headers["Cache-Control"] = "no-cache"
        return response
