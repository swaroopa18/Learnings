function memoize(fn) {
  const cache = new Map();

  return (...args) => {
    const key = JSON.stringify(args);

    if (cache.has(key)) {
      return cache.get(key);
    }

    const result = fn(...args);
    cache.set(key, result);

    return result;
  };
}


//binding this

function memoize(fn) {
    const cache = new Map();

    return function (...args) {
        const key = JSON.stringify(args);

        if (cache.has(key)) {
            return cache.get(key);
        }

        const result = fn.apply(this, args);

        cache.set(key, result);

        return result;
    };
}

const user1 = {
    tax: 10,
    calculate(price) {
        return price + this.tax;
    }
};

const user2 = {
    tax: 20,
    calculate: user1.calculate
};

const memoizedCalculate = memoize(user1.calculate);

console.log(memoizedCalculate.call(user1, 100));
console.log(memoizedCalculate.call(user2, 100));