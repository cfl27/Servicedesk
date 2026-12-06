from flask import jsonify, request, abort, current_app, send_from_directory
from app.api import api
from app.models import Incident, User, Comment
from app import db


@api.route("/incidents")
def get_incidents():
    incidents = Incident.query.all()

    result = []

    for incident in incidents:
        result.append({
            "id": incident.id,
            "title": incident.title,
            "description": incident.description,
            "priority": incident.priority,
            "status": incident.status,
            "created_at": incident.created_at,
            "updated_at": incident.updated_at
        })

    return jsonify(result)


@api.route("/incidents/<int:id>")
def get_incident(id):
    incident = Incident.query.get_or_404(id)

    result = {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "priority": incident.priority,
        "status": incident.status,
        "created_at": incident.created_at,
        "updated_at": incident.updated_at
    }

    return jsonify(result)


@api.route("/incidents", methods=["POST"])
def create_incident():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        abort(400, "No se ha enviado JSON válido")

    title = data.get("title")
    description = data.get("description")
    priority = data.get("priority")
    status = data.get("status")

    if not title:
        abort(400, "Falta el campo title")

    if not description:
        abort(400, "Falta el campo description")

    if not priority:
        abort(400, "Falta el campo priority")

    if not status:
        abort(400, "Falta el campo status")

    incident = Incident(
        title=title,
        description=description,
        priority=priority,
        status=status
    )

    db.session.add(incident)
    db.session.commit()

    result = {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "priority": incident.priority,
        "status": incident.status,
        "created_at": incident.created_at,
        "updated_at": incident.updated_at
    }

    return jsonify(result), 201


@api.route("/incidents/<int:id>", methods=["PUT"])
def update_incident(id):
    incident = Incident.query.get_or_404(id)

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        abort(400, "No se ha enviado JSON válido")

    title = data.get("title")
    description = data.get("description")
    priority = data.get("priority")
    status = data.get("status")

    if title is not None:
        incident.title = title

    if description is not None:
        incident.description = description

    if priority is not None:
        incident.priority = priority

    if status is not None:
        incident.status = status

    db.session.commit()

    result = {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "priority": incident.priority,
        "status": incident.status,
        "created_at": incident.created_at,
        "updated_at": incident.updated_at
    }

    return jsonify(result)


@api.route("/incidents/<int:id>", methods=["DELETE"])
def delete_incident(id):
    incident = Incident.query.get_or_404(id)

    Comment.query.filter_by(incident_id=id).delete()

    db.session.delete(incident)
    db.session.commit()

    return "", 204


@api.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        abort(400, "No se ha enviado JSON válido")

    name = data.get("name")
    email = data.get("email")

    if not name:
        abort(400, "Falta el campo name")

    if not email:
        abort(400, "Falta el campo email")

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        abort(409, "Ya existe un usuario con ese email")

    user = User(
        name=name,
        email=email
    )

    db.session.add(user)
    db.session.commit()

    result = {
        "id": user.id,
        "name": user.name,
        "email": user.email
    }

    return jsonify(result), 201


@api.route("/incidents/<int:id>/comments", methods=["POST"])
def create_comment(id):
    incident = Incident.query.get_or_404(id)

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        abort(400, "No se ha enviado JSON válido")

    user_id = data.get("user_id")
    comment_text = data.get("comment")

    if user_id is None:
        abort(400, "Falta el campo user_id")

    if not comment_text:
        abort(400, "Falta el campo comment")

    user = User.query.get_or_404(user_id)

    comment = Comment(
        incident_id=incident.id,
        user_id=user.id,
        comment=comment_text
    )

    db.session.add(comment)
    db.session.commit()

    result = {
        "id": comment.id,
        "incident_id": comment.incident_id,
        "user_id": comment.user_id,
        "comment": comment.comment,
        "created_at": comment.created_at
    }

    return jsonify(result), 201


@api.route("/incidents/<int:id>/comments")
def get_comments(id):
    incident = Incident.query.get_or_404(id)

    comments = Comment.query.filter_by(
        incident_id=incident.id
    ).all()

    result = []

    for comment in comments:
        result.append({
            "id": comment.id,
            "incident_id": comment.incident_id,
            "user_id": comment.user_id,
            "comment": comment.comment,
            "created_at": comment.created_at
        })

    return jsonify(result)

@api.route("/openapi.yaml")
def openapi():
    return send_from_directory(
        current_app.root_path,
        "openapi.yaml",
        mimetype="application/yaml"
    )

@api.route("/docs")
def swagger():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>ServiceDesk API</title>
        <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
        <script>
            SwaggerUIBundle({
                url: "/api/openapi.yaml",
                dom_id: "#swagger-ui"
            });
        </script>
    </body>
    </html>
    """