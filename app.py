# app.py

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from datetime import datetime
import re
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "ebed8092c216e0c31ac05c422eb3aa88c9552d0d13cad4d2c74a246eaa923757"

# ---------------- EMAIL CONFIG ----------------
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "sh.kr9a@gmail.com"
app.config["MAIL_PASSWORD"] = "ckqj zjra alwo athe"
app.config["MAIL_DEFAULT_SENDER"] = "sh.kr9a@gmail.com"

mail = Mail(app)
serializer = URLSafeTimedSerializer(app.secret_key)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "jmzxi.0811",
    "database": "streetwear_syndicate",
    "autocommit": False
}

# --- Image Uploads Configuration ---
# This is for categories, we'll define a separate path for products
UPLOAD_FOLDER = 'static/images/categories'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapped

# ---------------- PASSWORD VALIDATION ----------------
def get_password_strength_message(password):
    """
    Check password strength and return a specific message.
    Returns None if the password is strong.
    """
    if len(password) < 8:
        return "Password is too weak. It must be at least 8 characters long."
    if len(password) > 24:
        return "Password is too long. It must be at most 24 characters."
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return "Password must contain at least one special character."
    
    return None

# ---------------- AUTH ----------------
@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM admin_acc WHERE username=%s", (username,))
            user = cur.fetchone()
            if user and check_password_hash(user["hashed_password"], password):
                session["user_id"] = user["admin_id"]
                session["username"] = user["username"]
                return redirect(url_for("dashboard"))
            flash("Invalid login.", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        firstName = request.form["firstname"]
        lastName = request.form["lastname"]
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]

        password_error = get_password_strength_message(password)
        if password_error:
            flash(f"❌ {password_error}", "danger")
            return redirect(url_for("register"))

        hashed = generate_password_hash(password)
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("""INSERT INTO admin_acc (firstName, lastName, email, username, hashed_password) 
                        VALUES (%s, %s, %s, %s, %s)""", (firstName, lastName, email, username, hashed))
            conn.commit()
            flash("✅ Registered successfully. Please login.", "success")
            return redirect(url_for("login"))
        except mysql.connector.Error as e:
            conn.rollback()
            flash(f"❌ Error registering: {e}", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("register.html")

@app.route("/logout")
def logout():
    if 'username' in session:
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("UPDATE admin_acc SET last_seen = %s WHERE username = %s",
                        (datetime(1970, 1, 1), session['username']))
            conn.commit()
        finally:
            cur.close()
            conn.close()

    session.clear()
    return redirect(url_for("login"))


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT COUNT(*) AS online_users
            FROM admin_acc
            WHERE last_seen >= NOW() - INTERVAL 5 MINUTE
        """)
        online_users = cursor.fetchone()['online_users']

        cursor.execute("SELECT COUNT(*) as count FROM products")
        prod_count = cursor.fetchone()['count']

    finally:
        cursor.close()
        conn.close()

    return render_template(
        'dashboard.html',
        online_users=online_users,
        prod_count=prod_count
    )

# ---------------- USER MANAGEMENT ----------------
@app.route('/user_management')
@login_required
def user_management():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        # Fetch all accounts from admin_acc table
        cur.execute("SELECT admin_id, username, email, role FROM admin_acc")
        users = cur.fetchall()
    except mysql.connector.Error as e:
        flash(f"❌ Error loading users: {e}", "danger")
        users = []
    finally:
        cur.close()
        conn.close()

    return render_template('user_management.html', users=users)


@app.route("/promote/<int:user_id>")
@login_required
def promote_user(user_id):
    # Only allow admins to promote
    if session.get("role") != "admin":
        flash("❌ Unauthorized access.", "danger")
        return redirect(url_for("dashboard"))

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE admin_acc SET role='admin' WHERE admin_id=%s", (user_id,))
        conn.commit()
        flash("✅ User promoted to admin!", "success")
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error promoting user: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("user_management"))


@app.route("/demote/<int:user_id>")
@login_required
def demote_user(user_id):
    # Only allow admins to demote
    if session.get("role") != "admin":
        flash("❌ Unauthorized access.", "danger")
        return redirect(url_for("dashboard"))

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE admin_acc SET role='user' WHERE admin_id=%s", (user_id,))
        conn.commit()
        flash("✅ User demoted to user!", "success")
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error demoting user: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("user_management"))

# ---------------- PARA HINDI LANG MA READ YUNG SEARCH ----------------

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    # You can make it functional later, for now it just redirects back
    flash(f"Search feature not yet implemented. You searched for: {query}", "info")
    return redirect(url_for('dashboard'))

# ---------------- PARA HINDI LANG MA READ YUNG SEARCH ----------------

# ---------------- PRODUCTS ----------------
@app.route("/products")
@login_required
def products():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM products ORDER BY product_id ASC")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return render_template("products.html", products=rows)



@app.route("/products/add", methods=["POST"])
@login_required
def add_product():
    conn = get_db()
    cur = conn.cursor()
    try:
        product_name = request.form.get("product_name")
        category = request.form.get("category")
        price = request.form.get("price")
        stocks = request.form.get("stocks")
        size = request.form.get("size")

        photo_filename = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '' and allowed_file(file.filename):
                photo_filename = secure_filename(file.filename)
                product_upload_folder = 'static/uploads'
                if not os.path.exists(product_upload_folder):
                    os.makedirs(product_upload_folder)
                file.save(os.path.join(product_upload_folder, photo_filename))

        cur.execute("""
            INSERT INTO products (photo, product_name, category, price, stocks, size)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (photo_filename, product_name, category, price, stocks, size))
        conn.commit()
        flash("✅ Product added successfully!", "success")
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error adding product: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("products"))


@app.route("/products/edit/<int:id>", methods=["POST"])
@login_required
def edit_product(id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        # Fetch existing product to get old photo name if needed
        cur.execute("SELECT photo FROM products WHERE product_id=%s", (id,))
        product = cur.fetchone()
        
        product_name = request.form.get("product_name")
        category = request.form.get("category")
        price = request.form.get("price")
        stocks = request.form.get("stocks")
        size = request.form.get("size")

        photo_filename = product['photo'] if product else None # Keep old photo by default

        # Check if a new photo was uploaded
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '' and allowed_file(file.filename):
                # NOTE: You might want to delete the old photo from the filesystem here
                photo_filename = secure_filename(file.filename)
                product_upload_folder = 'static/uploads'
                if not os.path.exists(product_upload_folder):
                    os.makedirs(product_upload_folder)
                file.save(os.path.join(product_upload_folder, photo_filename))

        cur.execute("""
            UPDATE products 
            SET photo=%s, product_name=%s, category=%s, price=%s, stocks=%s, size=%s
            WHERE product_id=%s
        """, (
            photo_filename,
            product_name,
            category,
            price,
            stocks,
            size,
            id
        ))
        conn.commit()
        flash("✅ Product updated successfully!", "success")
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error updating product: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    
    return redirect(url_for("products"))


@app.route("/products/delete/<int:id>", methods=["POST"])
@login_required
def delete_product(id):
    conn = get_db()
    cur = conn.cursor()
    try:
        # 1️⃣ Delete the selected product
        cur.execute("DELETE FROM products WHERE product_id = %s", (id,))
        conn.commit()

        # 2️⃣ Reorder remaining IDs sequentially
        cur.execute("SET @count = 0;")
        cur.execute("UPDATE products SET product_id = (@count := @count + 1) ORDER BY product_id;")
        cur.execute("ALTER TABLE products AUTO_INCREMENT = 1;")
        conn.commit()

        flash("✅ Product deleted and IDs reordered successfully!", "success")

    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error deleting product: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("products"))




# ---------------- CATEGORIES ----------------
@app.route("/category")
@login_required
def category():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM categories ORDER BY category_id ASC")
        rows = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return render_template("category.html", categories=rows)


@app.route("/category/add", methods=["POST"])
@login_required
def add_category():
    conn = get_db()
    cur = conn.cursor()

    category_name = request.form.get("category_name")
    description = request.form.get("description")
    file = request.files.get("category_image")

    filename = None
    if file and file.filename != "" and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(filepath)

    try:
        cur.execute(
            "INSERT INTO categories (category_name, description, category_image) VALUES (%s, %s, %s)",
            (category_name, description, filename)
        )
        conn.commit()
        flash("✅ Category added successfully!", "success")
    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error adding category: {e}", "danger")
    finally:
        cur.close()
        conn.close()

    return redirect(url_for("category"))

@app.route("/category/edit/<int:id>", methods=["GET", "POST"])
@login_required
def category_edit(id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        if request.method == "POST":
            category_name = request.form["category_name"]
            description = request.form.get("description")
            update_fields = ["category_name=%s", "description=%s"]
            values = [category_name, description]

            # Handle new image upload
            if "category_image" in request.files:
                file = request.files["category_image"]
                if file and file.filename != "" and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
                    file.save(filepath)
                    update_fields.append("category_image=%s")
                    values.append(filename)

            values.append(id)
            sql = f"UPDATE categories SET {', '.join(update_fields)} WHERE category_id=%s"
            cur.execute(sql, tuple(values))
            conn.commit()
            return redirect(url_for("category"))

        # GET request → fetch category
        cur.execute("SELECT * FROM categories WHERE category_id=%s", (id,))
        row = cur.fetchone()
    finally:
        cur.close()
        conn.close()
    return render_template("category_edit.html", category=row)




@app.route("/category/delete/<int:id>", methods=["POST"])
@login_required
def delete_category(id):
    conn = get_db()
    cur = conn.cursor()
    try:
        # 1️⃣ Delete the selected category
        cur.execute("DELETE FROM categories WHERE category_id = %s", (id,))
        conn.commit()

        # 2️⃣ Reorder remaining IDs sequentially
        cur.execute("SET @count = 0;")
        cur.execute("UPDATE categories SET category_id = (@count := @count + 1) ORDER BY category_id;")
        cur.execute("ALTER TABLE categories AUTO_INCREMENT = 1;")
        conn.commit()

        flash("✅ Category deleted and IDs reordered successfully!", "success")

    except mysql.connector.Error as e:
        conn.rollback()
        flash(f"❌ Error deleting category: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("category"))



@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM admin_acc WHERE email=%s", (email,))
            user = cur.fetchone()

            if user:
                token = serializer.dumps(email, salt="password-reset-salt")
                reset_url = url_for("reset_password", token=token, _external=True)

                msg = Message("Password Reset - Streetwear Syndicate", recipients=[email])
                msg.body = f"""
Hello {user['firstName']} {user['lastName']},

We received a request to reset your password. 
Click the link below to set a new password (valid for 10 minutes):

{reset_url}

If you did not request this, please ignore this email.
"""
                try:
                    mail.send(msg)
                    flash("✅ Reset link has been sent to your email.", "success")
                except Exception as e:
                    flash(f"❌ Could not send email: {e}", "danger")
            else:
                flash("❌ Email not found.", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template("forgot_password.html")

# app.py (continuation)

@app.route("/reset_password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        email = serializer.loads(token, salt="password-reset-salt", max_age=600)  # 10 min expiry
    except Exception:
        flash("❌ The reset link is invalid or has expired.", "danger")
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        new_password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if new_password != confirm_password:
            flash("❌ Passwords do not match.", "danger")
            return redirect(url_for("reset_password", token=token))

        password_error = get_password_strength_message(new_password)
        if password_error:
            flash(f"❌ {password_error}", "danger")
            return redirect(url_for("reset_password", token=token))

        hashed = generate_password_hash(new_password)

        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("UPDATE admin_acc SET hashed_password=%s WHERE email=%s", (hashed, email))
            conn.commit()
            flash("✅ Your password has been reset. Please login.", "success")
            return redirect(url_for("login"))
        except mysql.connector.Error as e:
            conn.rollback()
            flash(f"❌ Error resetting password: {e}", "danger")
        finally:
            cur.close()
            conn.close()

    return render_template("reset_password.html", token=token)


# ---------------- LAST SEEN TRACKER ----------------
@app.before_request
def update_last_seen():
    if 'username' in session:
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("UPDATE admin_acc SET last_seen=%s WHERE username=%s",
                        (datetime.now(), session['username']))
            conn.commit()
        finally:
            cur.close()
            conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)



