# E-Commerce API with Flask

A fully functional RESTful API for an e-commerce platform built with Flask, Flask-SQLAlchemy, Flask-Marshmallow, and MySQL. This API manages Users, Orders, and Products with proper One-to-Many and Many-to-Many relationships.

## 📋 Table of Contents
- [Features](#features)
- [Database Schema](#database-schema)
- [Installation](#installation)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Project Structure](#project-structure)

## ✨ Features

- **User Management**: Full CRUD operations for users
- **Product Management**: Complete product catalog management
- **Order Management**: Create and manage orders with multiple products
- **Relational Database Design**:
  - One-to-Many: One User → Many Orders
  - Many-to-Many: Many Orders ←→ Many Products
- **Data Validation**: Using Marshmallow schemas
- **Duplicate Prevention**: Prevents adding the same product to an order twice
- **RESTful Architecture**: Following REST best practices

## 🗃 Database Schema

### User Table
- `id`: Integer, Primary Key, Auto-increment
- `name`: String(100), Not Null
- `address`: String(200), Not Null
- `email`: String(100), Unique, Not Null

### Order Table
- `id`: Integer, Primary Key, Auto-increment
- `order_date`: DateTime, Not Null
- `user_id`: Integer, Foreign Key → User.id

### Product Table
- `id`: Integer, Primary Key, Auto-increment
- `product_name`: String(100), Not Null
- `price`: Float, Not Null

### Order_Product Association Table
- `order_id`: Integer, Foreign Key → Order.id, Primary Key
- `product_id`: Integer, Foreign Key → Product.id, Primary Key

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- MySQL Server
- MySQL Workbench (optional, for database management)

### Step 1: Set Up MySQL Database

1. Open MySQL Workbench or MySQL command line
2. Create a new database:
```sql
CREATE DATABASE ecommerce_api;
```

### Step 2: Clone and Set Up Virtual Environment

```bash
# Navigate to your project directory
cd path/to/new-api-python

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

### Update Database URI

Open `app.py` and update line 17 with your MySQL credentials:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:YOUR_PASSWORD@localhost/ecommerce_api'
```

Replace `YOUR_PASSWORD` with your actual MySQL root password.

### Initialize Database Tables

After configuration, initialize the database tables by making a POST request to:

```
POST http://localhost:5000/init-db
```

Or use the Python shell:
```python
from app import app, db

with app.app_context():
    db.create_all()
```

## 🔌 API Endpoints

### Home
- **GET** `/` - API information and available endpoints

### User Endpoints

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| GET | `/users` | Retrieve all users | None |
| GET | `/users/<id>` | Retrieve user by ID | None |
| POST | `/users` | Create new user | `{"name": "string", "email": "string", "address": "string"}` |
| PUT | `/users/<id>` | Update user by ID | `{"name": "string", "email": "string", "address": "string"}` (all optional) |
| DELETE | `/users/<id>` | Delete user by ID | None |

#### Example: Create User
```json
POST /users
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "address": "123 Main St, City, State"
}
```

### Product Endpoints

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| GET | `/products` | Retrieve all products | None |
| GET | `/products/<id>` | Retrieve product by ID | None |
| POST | `/products` | Create new product | `{"product_name": "string", "price": number}` |
| PUT | `/products/<id>` | Update product by ID | `{"product_name": "string", "price": number}` (all optional) |
| DELETE | `/products/<id>` | Delete product by ID | None |

#### Example: Create Product
```json
POST /products
Content-Type: application/json

{
  "product_name": "Laptop",
  "price": 999.99
}
```

### Order Endpoints

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| POST | `/orders` | Create new order | `{"user_id": number, "order_date": "ISO datetime"}` |
| PUT | `/orders/<order_id>/add_product/<product_id>` | Add product to order | None |
| DELETE | `/orders/<order_id>/remove_product/<product_id>` | Remove product from order | None |
| GET | `/orders/user/<user_id>` | Get all orders for a user | None |
| GET | `/orders/<order_id>/products` | Get all products in an order | None |

#### Example: Create Order
```json
POST /orders
Content-Type: application/json

{
  "user_id": 1,
  "order_date": "2026-03-06T10:30:00"
}
```
Note: `order_date` is optional. If not provided, current timestamp will be used.

#### Example: Add Product to Order
```
PUT /orders/1/add_product/1
```

## 🧪 Testing

### Using Postman

1. **Start the Flask Application**
   ```bash
   python app.py
   ```
   The server will run on `http://localhost:5000`

2. **Initialize Database**
   - Method: POST
   - URL: `http://localhost:5000/init-db`

3. **Test User Endpoints**
   - Create a user (POST `/users`)
   - Get all users (GET `/users`)
   - Get specific user (GET `/users/1`)
   - Update user (PUT `/users/1`)

4. **Test Product Endpoints**
   - Create products (POST `/products`)
   - Get all products (GET `/products`)
   - Update products (PUT `/products/1`)

5. **Test Order Endpoints**
   - Create an order (POST `/orders`)
   - Add products to order (PUT `/orders/1/add_product/1`)
   - Get user orders (GET `/orders/user/1`)
   - Get order products (GET `/orders/1/products`)

### Postman Collection

Create a new collection in Postman with the following requests:

1. **Initialize DB** - POST to `/init-db`
2. **Create User** - POST to `/users`
3. **Get All Users** - GET to `/users`
4. **Get User by ID** - GET to `/users/1`
5. **Update User** - PUT to `/users/1`
6. **Delete User** - DELETE to `/users/1`
7. **Create Product** - POST to `/products`
8. **Get All Products** - GET to `/products`
9. **Get Product by ID** - GET to `/products/1`
10. **Update Product** - PUT to `/products/1`
11. **Delete Product** - DELETE to `/products/1`
12. **Create Order** - POST to `/orders`
13. **Add Product to Order** - PUT to `/orders/1/add_product/1`
14. **Remove Product from Order** - DELETE to `/orders/1/remove_product/1`
15. **Get User Orders** - GET to `/orders/user/1`
16. **Get Order Products** - GET to `/orders/1/products`

Export your Postman collection and save it in the project folder as `E-Commerce_API.postman_collection.json`.

### Verifying Data in MySQL

Use MySQL Workbench to verify data:

```sql
-- View all tables
SHOW TABLES;

-- View users
SELECT * FROM users;

-- View orders with user information
SELECT o.id, o.order_date, u.name 
FROM orders o 
JOIN users u ON o.user_id = u.id;

-- View order-product relationships
SELECT o.id as order_id, p.product_name, p.price
FROM orders o
JOIN order_product op ON o.id = op.order_id
JOIN products p ON op.product_id = p.id;
```

## 📁 Project Structure

```
new-api-python/
│
├── app.py                          # Main application file
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
└── E-Commerce_API.postman_collection.json  # Postman test collection (to be created)
```

## 🎯 Key Implementation Details

### Relationships

**One-to-Many (User → Orders)**
```python
# In User model
orders: Mapped[List["Order"]] = relationship('Order', back_populates='user', cascade='all, delete-orphan')

# In Order model
user: Mapped["User"] = relationship('User', back_populates='orders')
```

**Many-to-Many (Orders ←→ Products)**
```python
# Association table
order_product = Table(
    'order_product',
    Base.metadata,
    Column('order_id', Integer, ForeignKey('orders.id'), primary_key=True),
    Column('product_id', Integer, ForeignKey('products.id'), primary_key=True)
)

# In Order model
products: Mapped[List["Product"]] = relationship('Product', secondary=order_product, back_populates='orders')

# In Product model
orders: Mapped[List["Order"]] = relationship('Order', secondary=order_product, back_populates='products')
```

### Marshmallow Schemas

Key feature: `include_fk = True` in OrderSchema to include foreign key fields:

```python
class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        load_instance = True
        include_fk = True  # Important for including user_id
```

### Duplicate Prevention

The `add_product_to_order` endpoint checks if a product already exists in an order:

```python
if product in order.products:
    return jsonify({"error": "Product already exists in this order"}), 400
```

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify MySQL is running
   - Check username and password in database URI
   - Ensure database `ecommerce_api` exists

2. **Module Import Errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

3. **Table Already Exists Error**
   - Drop existing tables in MySQL Workbench
   - Or use `db.drop_all()` before `db.create_all()`

## 📝 License

This project is created for educational purposes as part of Coding Temple curriculum.

## 👨‍💻 Author

Jake - Coding Temple Student

---

**Note**: Remember to never commit your MySQL password to version control. Consider using environment variables for sensitive configuration.
