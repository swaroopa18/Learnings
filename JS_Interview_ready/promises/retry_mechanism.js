const mockAPI = (delay) => {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            if (Math.random() < 0.3) {
                resolve([{ name: 'swaroopa', id: 123 }])
            } else {
                reject(new Error('Failed'))
            }
        }, delay)
    })
}

let attempts = 0
const MAX_DELAY = 300000
const MAX_ATTEMPTS = 3
const BASE_DELAY = 1000

const retryDelay = () => (BASE_DELAY) * (2 ** attempts)

let isSucceded = false


while (!isSucceded && attempts < MAX_ATTEMPTS) {
    console.log("-retryDelay", retryDelay())

    try {
        const result = await mockAPI(retryDelay())
        console.log("---result", result)
        isSucceded = true
    } catch (error) {
        console.log(error)
    }
    attempts++;
}

//using .then and .catch you cannot set the value, even if you set the value then it will updated in future by the time you already completed while loop execution
//but using recursive way you can achieve that


let result; // Outer variable to store the final value
let attempts = 0;

function attemptCall() {
    console.log("-retryDelay", retryDelay());
    attempts++;

    // Return the promise chain so we know when the whole process finishes
    return mockAPI(retryDelay())
        .then((res) => {
            console.log("---result", res);
            result = res; // Set the outer variable on success
        })
        .catch((error) => {
            console.log(error);

            // Retry if we haven't hit MAX_ATTEMPTS yet
            if (attempts < MAX_ATTEMPTS) {
                return attemptCall(); // Recursively call the next attempt
            }
        });
}

// Start the process and use `result` inside the final .then()
attemptCall().then(() => {
    console.log("Final result:", result);
});
