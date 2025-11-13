from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///products.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        """Convert product object to dictionary for JSON response"""
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "category": self.category,
            "stock": self.stock
        }

# @app.before_first_request
# def create_tables():
#     db.create_all()

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return jsonify({"message": "Welcome to Product API for E-commerce Company!"})


# CREATE a new product
@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.get_json()

    if not data or not all(k in data for k in ("name", "price", "category", "stock")):
        return jsonify({"error": "Missing required fields"}), 400

    new_product = Product(
        name=data['name'],
        price=data['price'],
        category=data['category'],
        stock=data['stock']
    )
    db.session.add(new_product)
    db.session.commit()

    return jsonify({"message": "Product added successfully", "product": new_product.to_dict()}), 201


# READ all products
@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([p.to_dict() for p in products])


# READ single product by ID
@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict())


# UPDATE product
@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json()
    if 'id' in data: product.id = data['id']
    if 'name' in data: product.name = data['name']
    if 'price' in data: product.price = data['price']
    if 'category' in data: product.category = data['category']
    if 'stock' in data: product.stock = data['stock']

    db.session.commit()
    return jsonify({"message": "Product updated successfully", "product": product.to_dict()})


# DELETE product
@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    db.session.delete(product)
    db.session.commit()
    return jsonify({"message": "Product deleted successfully"})


if __name__ == '__main__':
    app.run(debug=True)
