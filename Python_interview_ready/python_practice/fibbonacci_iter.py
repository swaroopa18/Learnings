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


class Fibbonnaci:
    def __init__(self,n):
        self.n = n
        self.a, self.b = 0, 1
        self.count = 0

    def __iter__(self):
        return self
    
    def __next__(self):
        if self.count >= self.n:
            raise StopIteration
        if self.count == 0:
            self.count+=1
            return 0
        if self.count==1:
            self.count+=1
            return 1
        
        self.a, self.b = self.b, self.a+self.b
        self.count += 1

        return self.b