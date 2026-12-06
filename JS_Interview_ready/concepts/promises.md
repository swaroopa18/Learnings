```javascript
const cart = ['', '', '']

createOrder(cart) // orderID

completePayment()
```

- These scenario is that we cannont complete the payment before creatng the order
- completePyament depends on createOrder
- how to handle -> using callback

```javascript
const cart = ['', '', '']

createOrder(cart, function (){
    completePayment(orderID)
})
```

- issue is inversion of control
- but what if create order never calls the payment api, what it calls mutiple time
- we have given responsibility of completePayment to createOrder
- isn't riksy?
- we given responsibility to other function which is not in our control
- Here i use the promises

```javascript
const cart = ['', '', '']

const promise = createOrder(cart) //async

completePayment()
```

- here comes promises
- createorder return a promise and then we will attach our call back function


```javascript
const cart = ['', '', '']

const promise = createOrder(cart) //async

promise
    .then(()=>{
        completePayment()
    }).
    catch(()=>{})
```
- intially we are not sure when will createOrder calls or not 
- now we have gurantee that createOrder calls the completePayment only once

- promises are immutable, because while promise fullfilled or pending, no one can edit it
- Promise is object which hold the result of an asynchronous operation which will eventually success or fail

# Callback hell means

- Callback Hell is a situation where multiple asynchronous operations depend on one another, resulting in deeply nested callback functions.

```javascript
createOrder(cart, function(orderId) {

    completePayment(orderId, function(paymentInfo) {

        showOrderSummary(paymentInfo, function(summary) {

            updateWallet(summary, function(walletInfo) {

                sendNotification(walletInfo, function() {

                    console.log("Order completed");

                });

            });

        });

    });

});
```


Problems with Callback Hell
1. Poor readability, Difficult debugging
3. Difficult maintenance: Adding or modifying operations becomes harder.
4. Inversion of Control: We hand over callback execution responsibility to another function.
5. Error handling: Handling errors at every nested level becomes complicated.

```javascript
createOrder(cart)
    .then(function(orderId) {
        return completePayment(orderId);
    })
    .then(function(paymentInfo) {
        return showOrderSummary(paymentInfo);
    })
    .then(function(summary) {
        return updateWallet(summary);
    })
    .then(function(walletInfo) {
        return sendNotification(walletInfo);
    })
    .then(function() {
        console.log("Order completed");
    })
    .catch(function(error) {
        console.log(error);
    });
```


----------------------------------

```javascript
const cart = ['', '', '']

const promise = createOrder(cart) // orderID

promise.then(()=>{
    completePayment()
})

//function 
function createOrder = (cart)=> {
    const pr = new Promise((resolve, reject)=>{
        // create order
        // validate cart
        // return orderId or fail

        if (!validate(cart)){
            const err = new Error('Cart is not valid')
            reject(err)
        }

        order = db.createOrder(cart)
        resolve(order.id)
    })
    return pr
}

```

- await does not block the entire JavaScript program. It pauses only the current async function while other JavaScript can continue running.

Q: Why do we need async before a function that uses await, and why does JavaScript throw an error if we omit it?
1. async tells the JavaScript engine that the function can pause execution while waiting for a Promise without blocking the main thread and will always return a Promise
1. async makes a function always return a Promise.
2. The await keyword pauses the execution of the current async function until the awaited Promise settles.
3. Other JavaScript code can continue executing while that function is paused.
4. Once the Promise fulfills, the remaining lines inside the async function execute.