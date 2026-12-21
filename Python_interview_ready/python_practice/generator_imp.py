// Gerenator using __iter__ and __next__

class Counter:
    def __init__(self, count):
        self.count = count
    def __iter__(self):
        return self
    def __next__(self):
        if (self.count<=0):
            raise StopIteration
        value = self.count
        self.count-=1
        return value

counter = Counter(3)
print(next(counter))
print(next(counter))
print(next(counter))
print(next(counter))
print(next(counter))