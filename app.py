from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Medicine, Notification
import os
import json
import google.generativeai as genai

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///getmeds.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# --- CONFIGURE GEMINI API ---
# Make sure to set your API key in your environment variables, or paste it here
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

db.init_app(app)
with app.app_context():
    db.create_all()
    if Notification.query.first() is None:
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
    q = request.args.get("q", "").strip()
    
    if not q:
        return jsonify([])

    try:
        # Step 1: Get broad candidates from your DB using the method you already wrote!
        # We increase the limit to 20 to give Gemini more options to choose from.
        db_candidates = Medicine.search(q, limit=20)
        
        if not db_candidates:
            return jsonify([])

        # Step 2: Ask Gemini to filter/rank them based on user intent
        prompt = f"""
        A user is searching for medicines on a pharmacy app. Their search query is: "{q}"
        
        Here is a JSON list of candidate medicines pulled from the database:
        {json.dumps(db_candidates)}
        
        Based on the user's query, return ONLY the medicines from the list that are highly relevant. 
        Consider typos, generic vs brand names, and symptoms.
        Return the result strictly as a JSON array of objects, keeping the exact same keys.
        Do not include any markdown formatting or backticks.
        """
        
        # Step 3: Get Gemini's response
        response = model.generate_content(prompt)
        ai_text = response.text.strip()
        
        # Clean up the response just in case Gemini adds markdown backticks
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:-3].strip()
        elif ai_text.startswith("```"):
            ai_text = ai_text[3:-3].strip()
            
        # Parse the JSON back into a Python object
        results = json.loads(ai_text)
        
        return jsonify(results)

    except Exception as e:
        print(f"Search API Error: {e}")
        # Fallback: If Gemini API fails or throws an error, just return the DB search results
        return jsonify(db_candidates)


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("prescription")
    if file:
        # TODO: save file, e.g. file.save(f"uploads/{file.filename}")
        pass
    return redirect(url_for("main"))


if __name__ == "__main__":
    app.run(debug=True)