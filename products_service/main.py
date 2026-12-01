from fastapi import FastAPI, Depends
from model import Product
from database import session, engine
import database_models 
from sqlalchemy.orm import Session

app = FastAPI()

@app.get('/')
def greet():
    return "hello"


products = [
    Product(id=1, name='Phone', description='Budget phone', price='99', quantity=100),
    Product(id=2, name='Laptop', description='Budget laptop', price='999', quantity=200),
    Product(id=3, name='Pen', description='Budget pen', price='1.99', quantity=500),
    Product(id=4, name='Tabel', description='Budget table', price='49', quantity=20),
]

database_models.Base.metadata.create_all(bind=engine)

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db=session()

    count = db.query(database_models.Product).count

    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))

    db.commit()

init_db()


@app.get('/products')
def get_all_products(db: Session = Depends(get_db)):
    products = db.query(database_models.Product).all()
    return products

@app.get('/product/{id}')
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if product:
        return product
    return 'Product not found'

@app.post('/product')
def add_product(product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return 'Product added successfully'

@app.put('/product')
def update_product(id:int, product: Product, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db_product.name = product.name
        db.commit()
    else:
        return 'Product not available'

@app.delete('/product')
def delete_product(id:int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:
        return 'Product not available'

