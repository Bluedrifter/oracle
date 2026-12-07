from flask import Blueprint, current_app, render_template, request

from ...core.history import log_prediction, recent
from .model import predict

bp = Blueprint("dancability", __name__, url_prefix="/dancability", template_folder="templates")


def verdict_for(score: float) -> str:
    if score >= 0.70:
        return "certified banger"
    if score >= 0.55:
        return "mildly groovy"
    return "stand perfectly still"


@bp.route("/", methods=["GET", "POST"])
def index():
    db = current_app.config["DB_PATH"]
    result, error = None, None

    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        if not title:
            error = "the oracle cannot judge a song that does not exist."
        else:
            try:
                score = predict(title[:80])
            except FileNotFoundError:
                error = "the oracle has lost its training data. this is not a drill."
            else:
                verdict = verdict_for(score)
                log_prediction(db, "dancability", title, verdict, score)
                result = {"title": title, "score": f"{score * 100:.1f}%", "verdict": verdict}

    return render_template(
        "dancability/index.html",
        result=result,
        error=error,
        history=recent(db, "dancability"),
    )