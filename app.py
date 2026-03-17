from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from marshmallow import fields
from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Float, ForeignKey, DateTime, Table, Column, select
from typing import List

# Initialize Flask app
app = Flask(__name__)


# Configure MySQL Database
# IMPORTANT: Replace <YOUR PASSWORD> with your actual MySQL password
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:your_password@localhost/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy Base
class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
db.init_app(app)




# Initialize Marshmallow
ma = Marshmallow(app)


# ========================================
# DATABASE MODELS
# ========================================

# Association Table for Many-to-Many relationship between Order and Product
order_product = Table(
    'order_product',
    Base.metadata,
    Column('order_id', Integer, ForeignKey('orders.id'), primary_key=True),
    Column('product_id', Integer, ForeignKey('products.id'), primary_key=True)
)


class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    
    # One-to-Many relationship: One User can have Many Orders
    orders: Mapped[List["Order"]] = relationship('Order', back_populates='user', cascade='all, delete-orphan')


class Order(Base):
    __tablename__ = 'orders'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Many-to-One relationship: Many Orders belong to One User
    user: Mapped["User"] = relationship('User', back_populates='orders')
    
    # Many-to-Many relationship: Many Orders can have Many Products
    products: Mapped[List["Product"]] = relationship(
        'Product', 
        secondary=order_product, 
        back_populates='orders'
    )


class Product(Base):
    __tablename__ = 'products'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Many-to-Many relationship: Many Products can belong to Many Orders
    orders: Mapped[List["Order"]] = relationship(
        'Order', 
        secondary=order_product, 
        back_populates='products'
    )


# ========================================
# MARSHMALLOW SCHEMAS
# ========================================

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True
        include_relationships = True
        
    orders = fields.Nested('OrderSchema', many=True, exclude=('user',))


class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        load_instance = True


class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        load_instance = True
        include_fk = True  # IMPORTANT: Include foreign keys in schema
        
    products = fields.Nested(ProductSchema, many=True)
    user = fields.Nested(UserSchema, exclude=('orders',))


# Initialize schema instances
user_schema = UserSchema()
users_schema = UserSchema(many=True)

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


# ========================================
# USER ENDPOINTS
# ========================================

@app.route('/users', methods=['GET'])
def get_users():
    """Retrieve all users"""
    users = db.session.scalars(select(User)).all()
    return jsonify(users_schema.dump(users)), 200


@app.route('/users/<int:id>', methods=['GET'])
def get_user(id):
    """Retrieve a user by ID"""
    user = db.session.get(User, id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user_schema.dump(user)), 200


@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('email') or not data.get('address'):
            return jsonify({"error": "Name, email, and address are required"}), 400
        
        # Check if email already exists
        existing_user = db.session.execute(
            select(User).where(User.email == data['email'])
        ).scalar_one_or_none()
        if existing_user:
            return jsonify({"error": "Email already exists"}), 400
        
        new_user = User(
            name=data['name'],
            email=data['email'],
            address=data['address']
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify(user_schema.dump(new_user)), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    """Update a user by ID"""
    try:
        user = db.session.get(User, id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            user.name = data['name']
        if 'address' in data:
            user.address = data['address']
        if 'email' in data:
            # Check if new email already exists (and it's not the current user's email)
            existing_user = db.session.execute(
                select(User).where(User.email == data['email'])
            ).scalar_one_or_none()
            if existing_user and existing_user.id != id:
                return jsonify({"error": "Email already exists"}), 400
            user.email = data['email']
        
        db.session.commit()
        return jsonify(user_schema.dump(user)), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    """Delete a user by ID"""
    try:
        user = db.session.get(User, id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({"message": f"User {id} deleted successfully"}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# ========================================
# PRODUCT ENDPOINTS
# ========================================

@app.route('/products', methods=['GET'])
def get_products():
    """Retrieve all products"""
    products = db.session.scalars(select(Product)).all()
    return jsonify(products_schema.dump(products)), 200


@app.route('/products/<int:id>', methods=['GET'])
def get_product(id):
    """Retrieve a product by ID"""
    product = db.session.get(Product, id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product_schema.dump(product)), 200


@app.route('/products', methods=['POST'])
def create_product():
    """Create a new product"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('product_name') or not data.get('price'):
            return jsonify({"error": "Product name and price are required"}), 400
        
        # Validate price is a positive number
        if float(data['price']) <= 0:
            return jsonify({"error": "Price must be a positive number"}), 400
        
        new_product = Product(
            product_name=data['product_name'],
            price=float(data['price'])
        )
        
        db.session.add(new_product)
        db.session.commit()
        
        return jsonify(product_schema.dump(new_product)), 201
    
    except ValueError:
        return jsonify({"error": "Invalid price format"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
    """Update a product by ID"""
    try:
        product = db.session.get(Product, id)
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'product_name' in data:
            product.product_name = data['product_name']
        if 'price' in data:
            if float(data['price']) <= 0:
                return jsonify({"error": "Price must be a positive number"}), 400
            product.price = float(data['price'])
        
        db.session.commit()
        return jsonify(product_schema.dump(product)), 200
    
    except ValueError:
        return jsonify({"error": "Invalid price format"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    """Delete a product by ID"""
    try:
        product = db.session.get(Product, id)
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({"message": f"Product {id} deleted successfully"}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# ========================================
# ORDER ENDPOINTS
# ========================================

@app.route('/orders', methods=['POST'])
def create_order():
    """Create a new order (requires user ID and optional order date)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('user_id'):
            return jsonify({"error": "User ID is required"}), 400
        
        # Check if user exists
        user = db.session.get(User, data['user_id'])
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        # Parse order_date if provided, otherwise use current time
        order_date = datetime.utcnow()
        if 'order_date' in data:
            try:
                order_date = datetime.fromisoformat(data['order_date'])
            except ValueError:
                return jsonify({"error": "Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)"}), 400
        
        new_order = Order(
            user_id=data['user_id'],
            order_date=order_date
        )
        
        db.session.add(new_order)
        db.session.commit()
        
        return jsonify(order_schema.dump(new_order)), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product_to_order(order_id, product_id):
    """Add a product to an order (prevents duplicates)"""
    try:
        order = db.session.get(Order, order_id)
        if not order:
            return jsonify({"error": "Order not found"}), 404
        
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        # Check if product is already in the order (prevent duplicates)
        if product in order.products:
            return jsonify({"error": "Product already exists in this order"}), 400
        
        order.products.append(product)
        db.session.commit()
        
        return jsonify({
            "message": f"Product {product_id} added to order {order_id} successfully",
            "order": order_schema.dump(order)
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def remove_product_from_order(order_id, product_id):
    """Remove a product from an order"""
    try:
        order = db.session.get(Order, order_id)
        if not order:
            return jsonify({"error": "Order not found"}), 404
        
        product = db.session.get(Product, product_id)
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        # Check if product is in the order
        if product not in order.products:
            return jsonify({"error": "Product not found in this order"}), 404
        
        order.products.remove(product)
        db.session.commit()
        
        return jsonify({
            "message": f"Product {product_id} removed from order {order_id} successfully",
            "order": order_schema.dump(order)
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    """Get all orders for a user"""
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    orders = db.session.scalars(select(Order).where(Order.user_id == user_id)).all()
    return jsonify(orders_schema.dump(orders)), 200


@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_order_products(order_id):
    """Get all products for an order"""
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    
    return jsonify(products_schema.dump(order.products)), 200


# ========================================
# DATABASE INITIALIZATION
# ========================================

@app.route('/init-db', methods=['POST'])
def init_db():
    """Initialize database tables (for development purposes)"""
    try:
        with app.app_context():
            db.create_all()
        return jsonify({"message": "Database tables created successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ========================================
# HOME ROUTE
# ========================================

@app.route('/')
def home():
    """API home route with available endpoints"""
    return jsonify({
        "message": "Welcome to E-Commerce API",
        "endpoints": {
            "users": {
                "GET /users": "Retrieve all users",
                "GET /users/<id>": "Retrieve a user by ID",
                "POST /users": "Create a new user",
                "PUT /users/<id>": "Update a user by ID",
                "DELETE /users/<id>": "Delete a user by ID"
            },
            "products": {
                "GET /products": "Retrieve all products",
                "GET /products/<id>": "Retrieve a product by ID",
                "POST /products": "Create a new product",
                "PUT /products/<id>": "Update a product by ID",
                "DELETE /products/<id>": "Delete a product by ID"
            },
            "orders": {
                "POST /orders": "Create a new order",
                "PUT /orders/<order_id>/add_product/<product_id>": "Add a product to an order",
                "DELETE /orders/<order_id>/remove_product/<product_id>": "Remove a product from an order",
                "GET /orders/user/<user_id>": "Get all orders for a user",
                "GET /orders/<order_id>/products": "Get all products for an order"
            },
            "database": {
                "POST /init-db": "Initialize database tables"
            }
        }
    }), 200


if __name__ == '__main__':
    app.run(debug=True)
