from flask import Flask, render_template, request, redirect, url_for, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "dev-only-not-secret")
db_url = os.environ.get("DATABASE_URL", "sqlite:///database.db")
if db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
app.config['SQLALCHEMY_DATABASE_URI'] = db_url
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


with app.app_context():
    db.create_all()


@app.route('/')
def home_page():
    return render_template('index.html')


@app.route('/home')
def home():
    return render_template('home.html')


@app.route('/profile')
def profile():
    return render_template('my-profile.html')


@app.route('/explore')
def explore():
    return render_template('explore.html')


@app.route('/categories')
def categories():
    return render_template('categories.html')


@app.route('/rabbit-hole')
def rabbit_hole():
    return render_template('rabbit-hole.html')


@app.route('/discovery')
def discovery():
    return render_template('discovery.html')


@app.route('/admin/')
def admin():
    if not session.get('is_admin'):
        abort(401)
    return render_template('admin.html')


@app.route("/library")
def library():
    if session.get('name'):
        return render_template('my-library.html')
    return render_template('library.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        password = request.form['password']
        if len(password) < 8:
            return render_template('register.html', error='Password must be at least 8 characters')

        user = User(
            name=request.form['name'],
            password=generate_password_hash(request.form['password']),
            email=request.form['email']

        )
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user is None or not check_password_hash(user.password, password):
            return render_template('login.html', error='Wrong email or password')

        session["name"] = user.name
        return redirect(url_for('home'))

    return render_template('login.html')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user is None or not check_password_hash(user.password, password) or not user.is_admin:
            return render_template('admin-login.html', error='Wrong email or password')

        session['name'] = user.name
        session['is_admin'] = True
        return redirect(url_for('admin'))

    return render_template("admin-login.html")


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home_page'))


@app.after_request
def no_cache(response):
    if response.mimetype == 'text/html':
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500


@app.errorhandler(401)
def unauthorized_error(e):
    return render_template('401.html'), 401


@app.errorhandler(503)
def service_unavailable(e):
    return render_template('503.html'), 503


if __name__ == '__main__':
    app.run(debug=True)
