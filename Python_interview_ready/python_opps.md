1. Instance and class varaibles
2. instance, cls, static methods
3. public, protected(_), and private(__) classes, and name mangling
4. Inner classes
5. MRO- Method resolution order
6. Inheritence
7. Operator overloading and overriding
8. Method overloading and overriding
9. abstract classes and abstract method in python
    - which has decleration but not implementation
    - you can't intiate abstract classes
    - child class should implement all the abstract class
    


```python
class Car:
    wheels = 4  # Class variable

    def __init__(self, model, price):
        #instance variables
        self.model = model
        self.price = price

    # 1. Instance Method
    def get_details(self):
        return f"Model: {self.model}, Price: {self.price}"

    # 2. Class Method
    @classmethod
    def change_wheels(cls, count):
        cls.wheels = count
        return f"Wheels updated to {cls.wheels}"

    # 3. Static Method
    @staticmethod
    def is_expensive(price):
        return price > 1000000


# Creating objects
car1 = Car("Hyundai i20", 800000)
car2 = Car("BMW", 2500000)


# Calling Instance Method
print(car1.get_details())
print(car2.get_details())

# Calling Class Method
print(Car.change_wheels(6))

# Calling Static Method
print(Car.is_expensive(2500000))
```


