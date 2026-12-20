from uuid import UUID

from flask import Response, abort, send_file
from flask.views import MethodView

import attachments


class FilesView(MethodView):
    def get(self, file_id: UUID, name: str) -> Response:
        path = attachments.find(file_id, name)
        if path is None:
            abort(404)

        download_name = "".join(char for char in name if char.isprintable())
        response = send_file(
            path, mimetype="application/octet-stream", as_attachment=True, download_name=download_name or "datei"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
