import requests
import time

from app import db
from app.models import Website, WebsiteCheck


def check_website(website):

    try:
        start_time = time.time()

        response = requests.get(
            website.url,
            timeout=10
        )

        end_time = time.time()

        response_time = (end_time - start_time) * 1000

        status_code = response.status_code

        if 200 <= status_code < 400:
            status = "UP"
        else:
            status = "DOWN"

    except requests.RequestException:

        status = "DOWN"
        response_time = None
        status_code = None

    check = WebsiteCheck(
        website_id=website.id,
        status=status,
        response_time=response_time,
        status_code=status_code
    )

    db.session.add(check)
    db.session.commit()

    return {
        "website": website.name,
        "status": status,
        "response_time_ms": response_time,
        "status_code": status_code
    }