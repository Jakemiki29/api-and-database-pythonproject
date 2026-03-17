# E-Commerce API - Setup Instructions

## Quick Setup Guide

### 1. MySQL Database Setup

1. **Open MySQL Workbench or MySQL Command Line**

2. **Create the database:**
   ```sql
   CREATE DATABASE ecommerce_api;
   ```

3. **Verify the database was created:**
   ```sql
   SHOW DATABASES;
   ```

### 2. Python Environment Setup

1. **Navigate to the project directory:**
   ```bash
   cd C:\Users\Jake\OneDrive\Coding-Temple\new-api-python
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### 3. Configure Database Connection

1. **Open `app.py`**

2. **Find line 17 and update with your MySQL password:**
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:YOUR_PASSWORD@localhost/ecommerce_api'
   ```
   Replace `YOUR_PASSWORD` with your actual MySQL root password.

### 4. Initialize Database Tables

**Option 1: Using the API endpoint**
1. Start the Flask app:
   ```bash
   python app.py
   ```

2. Open Postman and send a POST request to:
   ```
   http://localhost:5000/init-db
   ```

**Option 2: Using Python shell**
1. Open Python shell in the project directory:
   ```bash
   python
   ```

2. Run:
   ```python
   from app import app, db
   with app.app_context():
       db.create_all()
   exit()
   ```

### 5. Verify Database Tables

Open MySQL Workbench and run:
```sql
USE ecommerce_api;
SHOW TABLES;
```

You should see:
- users
- orders
- products
- order_product

### 6. Start the Application

```bash
python app.py
```

The API will be available at: `http://localhost:5000`

### 7. Test with Postman

1. **Import the Postman Collection:**
   - Open Postman
   - Click Import
   - Select `E-Commerce_API.postman_collection.json`

2. **Run the tests in order:**
   - Initialize Database (POST /init-db)
   - Create User (POST /users)
   - Create Product (POST /products)
   - Create Order (POST /orders)
   - Add Product to Order (PUT /orders/1/add_product/1)
   - Get User Orders (GET /orders/user/1)

## Troubleshooting

### Problem: ModuleNotFoundError
**Solution:** Make sure virtual environment is activated and dependencies are installed.
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### Problem: Can't connect to MySQL server
**Solution:**
1. Verify MySQL is running
2. Check your MySQL credentials in `app.py`
3. Ensure the database `ecommerce_api` exists

### Problem: Table already exists error
**Solution:**
```sql
USE ecommerce_api;
DROP TABLE order_product;
DROP TABLE orders;
DROP TABLE products;
DROP TABLE users;
```
Then re-run `db.create_all()`

### Problem: Access denied for user
**Solution:** Update your MySQL password in `app.py` line 17.

## Testing Checklist

- [ ] Database created successfully
- [ ] All tables created (users, orders, products, order_product)
- [ ] Flask app starts without errors
- [ ] Can create a user
- [ ] Can create a product
- [ ] Can create an order
- [ ] Can add product to order
- [ ] Can retrieve user orders
- [ ] Can retrieve order products
- [ ] Duplicate product prevention works

## Next Steps for Presentation

1. Prepare screenshots of:
   - Database schema in MySQL Workbench
   - Postman requests and responses
   - Key code sections (models, relationships, endpoints)

2. Demonstrate:
   - Creating a user
   - Creating products
   - Creating an order
   - Adding multiple products to an order
   - Showing the Many-to-Many relationship

3. Explain:
   - One-to-Many relationship (User → Orders)
   - Many-to-Many relationship (Orders ↔ Products)
   - How Marshmallow schemas work
   - How duplicate prevention works

Good luck with your presentation! 🚀
