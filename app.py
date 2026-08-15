from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Medicine, Notification
import os

app = Flask(__name__)
# Flask-SQLAlchemy resolves relative sqlite paths against app.instance_path
# automatically (creating the instance/ folder if needed) -- so just give
# it the filename, not "instance/getmeds.db".
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///getmeds.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
with app.app_context():
    db.create_all()  # creates the medicines + notifications tables if they don't exist yet
    # Real medicine data comes from your CSV -> run: python load_csv.py data/medicines.csv
    if Notification.query.first() is None:  # seed one demo row so /notifications isn't empty
        db.session.add(Notification(title="Meds Available", body="visit the store", link="#"))
        db.session.commit()


@app.route("/")
def loading():
    return render_template("loading.html")


@app.route("/main")
def main():
    return render_template("main.html")


@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        phone = request.form.get("phone")
        password = request.form.get("password")
        # TODO: verify credentials
        return redirect(url_for("main"))
    return render_template("signin.html")


@app.route("/notifications")
def notifications():
    all_notifications = Notification.query.order_by(Notification.created.desc()).all()
    return render_template("notif.html", messages=all_notifications)


@app.route("/notifications/<int:notif_id>/delete", methods=["POST"])
def delete_notification(notif_id):
    notif = Notification.query.get_or_404(notif_id)
    try:
        db.session.delete(notif)
        db.session.commit()
        return redirect(url_for("notifications"))
    except Exception as e:
        print(f"error:{e}")
        return f"error:{e}"


@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = Medicine.search(q, limit=5)
    return jsonify(results)


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("prescription")
    if file:
        # TODO: save file, e.g. file.save(f"uploads/{file.filename}")
        pass
    return redirect(url_for("main"))


if __name__ == "__main__":
    app.run(debug=True)
