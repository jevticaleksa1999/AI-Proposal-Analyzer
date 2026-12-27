from flask import Flask, render_template, request
from analyzer import load_profile, analyze_job

MAX_DESCRIPTION_LENGTH = 20000


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(MAX_CONTENT_LENGTH=256 * 1024, PROFILE_PATH=None)
    if config:
        app.config.update(config)

    @app.route("/", methods=["GET", "POST"])
    def index():
        job_text = ""
        result = None
        error = None
        status = 200
        try:
            profile = load_profile(app.config["PROFILE_PATH"])
        except (OSError, ValueError):
            app.logger.exception("Could not load candidate profile")
            profile = None
            error = "Unable to load the profile. Check the local JSON configuration."
            status = 500

        if request.method == "POST" and profile:
            job_text = request.form.get("job_description", "")
            if not job_text.strip():
                error = "Please paste a job description before analyzing."
                status = 400
            elif len(job_text) > MAX_DESCRIPTION_LENGTH:
                job_text = job_text[:MAX_DESCRIPTION_LENGTH]
                error = "The description exceeds 20,000 characters. Shorten it and try again."
                status = 400
            else:
                result = analyze_job(job_text, profile)

        return render_template("index.html", job_text=job_text, result=result,
                               profile=profile, error=error,
                               max_length=MAX_DESCRIPTION_LENGTH), status

    @app.errorhandler(413)
    def request_too_large(_error):
        return "Request too large. Submit a shorter job description.", 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
