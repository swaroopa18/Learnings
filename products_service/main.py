from fastapi import FastAPI

from model import Product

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

@app.get('/products')
def get_all_products():
    return products

@app.get('/product/{id}')
def get_product_by_id(id: int):
    for product in products:
        if product.id==id:
            return product
    return 'Product not available'

@app.post('/product')
def add_product(product: Product):
    products.append(product)
    return products

@app.put('/product')
def update_product(id:int, product: Product):
    for i, p in enumerate(products):
        if p.id==id:
            products[i] = product
            return 'Product updated successfully'
    return 'Product not available'


@app.delete('/product')
def delete_product(id:int):
    for i, product in enumerate(products):
        if product.id==id:
            del products[i]
            return 'Product deleted successfully'
    return 'Product not available'

