from flask import Blueprint, request, jsonify
from app import db
from app.models import Website
from app.monitor import check_website
from app.models import Website, WebsiteCheck

main = Blueprint("main", __name__)

# Add a website to database
@main.route("/websites", methods=["POST"])
def add_website():

    data = request.get_json()

    name = data.get("name")
    url = data.get("url")

    if not name or not url:
        return jsonify({"error": "Name and URL are required"}), 400

    existing = Website.query.filter_by(url=url).first()

    if existing:
        return jsonify({"error": "Website already exists"}), 409

    website = Website(name=name, url=url)

    db.session.add(website)
    db.session.commit()

    return jsonify({
        "message": "Website added successfully",
        "id": website.id,
        "name": website.name,
        "url": website.url
    }), 201

# Get all the websites in the database
@main.route("/websites", methods=["GET"])
def get_websites():

    websites = Website.query.all()

    result = []

    for website in websites:
        result.append({
            "id": website.id,
            "name": website.name,
            "url": website.url
        })

    return jsonify(result), 200

# Get the website with the given Id from the database
@main.route("/websites/<int:website_id>", methods=["GET"])
def get_website(website_id):

    website = db.session.get(Website, website_id)

    if not website:
        return jsonify({"error": "Website not found"}), 404

    return jsonify({
        "id": website.id,
        "name": website.name,
        "url": website.url
    }), 200

# Delete a website 
@main.route("/websites/<int:website_id>", methods=["DELETE"])
def delete_website(website_id):

    website = db.session.get(Website, website_id)

    if not website:
        return jsonify({"error": "Website not found"}), 404

    # Delete associated monitoring records
    WebsiteCheck.query.filter_by(
        website_id=website_id
    ).delete()

    # Delete the website
    db.session.delete(website)

    db.session.commit()

    return jsonify({
        "message": "Website deleted successfully"
    }), 200

# Update a website
@main.route("/websites/<int:website_id>", methods=["PUT"])
def update_website(website_id):

    website = db.session.get(Website, website_id)

    if not website:
        return jsonify({"error": "Website not found"}), 404

    data = request.get_json()

    website.name = data.get("name", website.name)
    website.url = data.get("url", website.url)

    db.session.commit()

    return jsonify({
        "message": "Website updated successfully",
        "id": website.id,
        "name": website.name,
        "url": website.url
    }), 200


# Checks if the website is UP or DOWN
@main.route("/websites/<int:website_id>/check", methods=["POST"])
def manually_check_website(website_id):

    website = db.session.get(Website, website_id)

    if not website:
        return jsonify({"error": "Website not found"}), 404

    result = check_website(website)

    return jsonify(result), 200

# Returns the history of the website
@main.route("/websites/<int:website_id>/history", methods=["GET"])
def get_website_history(website_id):

    website = db.session.get(Website, website_id)

    if not website:
        return jsonify({"error": "Website not found"}), 404

    checks = WebsiteCheck.query.filter_by(
        website_id=website_id
    ).order_by(
        WebsiteCheck.checked_at.desc()
    ).all()

    result = []

    for check in checks:
        result.append({
            "status": check.status,
            "response_time_ms": check.response_time,
            "status_code": check.status_code,
            "checked_at": check.checked_at.isoformat()
        })

    return jsonify(result), 200