from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from datetime import datetime
import json, uuid

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ================= MONGODB CONNECTION =================
client = MongoClient("mongodb://localhost:27017/")
db = client["pickle_store"]

users_collection = db["users"]
orders_collection = db["orders"]

# ================= PRODUCT DATA =================
products = {
    'non_veg_pickles': [
        {'id': 1, 'name': 'Chicken Pickle', 'weights': {'250': 600, '500': 1200, '1000': 1800}},
        {'id': 2, 'name': 'Fish Pickle', 'weights': {'250': 200, '500': 400, '1000': 800}},
        {'id': 3, 'name': 'Mutton Pickle', 'weights': {'250': 400, '500': 800, '1000': 1600}}
    ],

    'veg_pickles': [
        {'id': 4, 'name': 'Mango Pickle', 'weights': {'250': 150, '500': 280, '1000': 500}},
        {'id': 5, 'name': 'Lemon Pickle', 'weights': {'250': 120, '500': 220, '1000': 400}}
    ],

    'snacks': [
        {'id': 6, 'name': 'Banana Chips', 'weights': {'250': 300, '500': 600, '1000': 800}},
        {'id': 7, 'name': 'Chekkalu', 'weights': {'250': 350, '500': 700, '1000': 1000}}
    ]
}

# ================= HOME PAGE =================
@app.route('/')
def index():
    return render_template("index.html")

# ================= LOGIN =================
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = users_collection.find_one({"username": username})

        if user and check_password_hash(user["password"], password):

            session['logged_in'] = True
            session['username'] = username
            session['cart'] = []

            return redirect(url_for('home'))

        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")

# ================= SIGNUP =================
@app.route('/signup', methods=['GET','POST'])
def signup():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        existing_user = users_collection.find_one({"username": username})

        if existing_user:
            return render_template("signup.html", error="Username already exists")

        users_collection.insert_one({
            "username": username,
            "email": email,
            "password": password
        })

        return redirect(url_for('login'))

    return render_template("signup.html")

# ================= LOGOUT =================
@app.route('/logout')
def logout():

    session.clear()
    return redirect(url_for('login'))

# ================= HOME AFTER LOGIN =================
@app.route('/home')
def home():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    return render_template("home.html")

# ================= PRODUCT PAGES =================
@app.route('/non_veg_pickles')
def non_veg_pickles():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    return render_template("non_veg_pickles.html", products=products['non_veg_pickles'])

@app.route('/veg_pickles')
def veg_pickles():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    return render_template("veg_pickles.html", products=products['veg_pickles'])

@app.route('/snacks')
def snacks():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    return render_template("snacks.html", products=products['snacks'])

# ================= CART =================
@app.route('/cart')
def cart():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    return render_template("cart.html")

# ================= CHECKOUT =================
@app.route('/checkout', methods=['GET','POST'])
def checkout():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':

        name = request.form['name']
        address = request.form['address']
        phone = request.form['phone']
        payment_method = request.form['payment']

        cart_data = request.form.get("cart_data")
        total_amount = request.form.get("total_amount")

        try:

            cart_items = json.loads(cart_data)

            orders_collection.insert_one({
                "order_id": str(uuid.uuid4()),
                "username": session['username'],
                "name": name,
                "address": address,
                "phone": phone,
                "items": cart_items,
                "total_amount": total_amount,
                "payment_method": payment_method,
                "timestamp": datetime.now()
            })

            return redirect(url_for('success'))

        except Exception as e:
            print("Order Error:", e)
            return render_template("checkout.html", error="Order failed")

    return render_template("checkout.html")

# ================= SUCCESS PAGE =================
@app.route('/success')
def success():

    return render_template("success.html")

# ================= RUN SERVER =================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)