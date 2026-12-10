# singleton decrator
def singleton(cls):
  _instances = {}
  def get(self):
    print("printer")
  cls.get = get
  def get_instance(*args, **kwargs):
    if cls in _instances:
      return _instances[cls]
    _instances[cls] = cls(*args, **kwargs)
    return _instances[cls]
  return get_instance

@singleton
class Database:
  pass

d1=Database()
d2=Database()

print(d1, d2)
print(d1 is d2)

d1.get()
d2.get()


#singleton

class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance


db1 = Database()
db2 = Database()

print(db1 is db2)  # True