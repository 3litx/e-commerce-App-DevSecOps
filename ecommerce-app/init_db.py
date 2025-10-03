from app import create_app
from models import db
from models.models import User, Product

def init_database():
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if admin user already exists
        if not User.query.filter_by(email='admin@example.com').first():
            # Create admin user
            admin = User(
                email='admin@example.com',
                first_name='Admin',
                last_name='User',
                is_admin=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create sample products
            sample_products = [
                Product(
                    name='Wireless Bluetooth Headphones',
                    description='High-quality wireless headphones with noise cancellation',
                    price=99.99,
                    stock_quantity=50,
                    category='Electronics',
                    image_url='https://via.placeholder.com/300'
                ),
                Product(
                    name='Smart Watch',
                    description='Feature-rich smartwatch with health monitoring',
                    price=199.99,
                    stock_quantity=30,
                    category='Electronics',
                    image_url='https://via.placeholder.com/300'
                ),
                Product(
                    name='Cotton T-Shirt',
                    description='Comfortable 100% cotton t-shirt',
                    price=19.99,
                    stock_quantity=100,
                    category='Clothing',
                    image_url='https://via.placeholder.com/300'
                ),
                Product(
                    name='Laptop Backpack',
                    description='Durable laptop backpack with multiple compartments',
                    price=49.99,
                    stock_quantity=75,
                    category='Accessories',
                    image_url='https://via.placeholder.com/300'
                )
            ]
            
            for product in sample_products:
                db.session.add(product)
            
            db.session.commit()
            print('Database initialized with sample data!')
        else:
            print('Database already initialized!')

if __name__ == '__main__':
    init_database()
