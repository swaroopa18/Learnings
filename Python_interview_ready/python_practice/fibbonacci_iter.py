class Fibbonnaci:
    def __init__(self,n):
        self.n = n
        self.memo = {0: 0, 1: 1}
        self.count = 0

    def __iter__(self):
        return self
    
    def __next__(self):
        if self.count >= self.n:
            raise StopIteration

        if self.count not in self.memo:
            self.memo[self.count] = (
                self.memo[self.count - 1] +
                self.memo[self.count - 2]
            )

        result = self.memo[self.count]
        self.count += 1

        return result

n = Fibbonnaci(5)
print(next(n))
print(next(n))
print(next(n))
print(next(n))
print(next(n))
print(next(n))