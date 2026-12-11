from app import db

class Website(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    url = db.Column(db.String(500), unique=True, nullable=False)

class WebsiteCheck(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    website_id = db.Column(
        db.Integer,
        db.ForeignKey("website.id"),
        nullable=False
    )

    status = db.Column(db.String(20), nullable=False)

    response_time = db.Column(db.Float)

    status_code = db.Column(db.Integer)

    checked_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )