import { StyleSheet, Text, View, Button } from 'react-native';
import {useState, useEffect, useRef} from 'react';

const usePrevious = (state)=>{
  const ref = useRef();
  useEffect(()=>{
    ref.current = state
  }, [state])
  return ref.current
}

export default function App() {
  const [count, setCount] = useState(0);
  const previousCount = usePrevious(count);

  const handleClick = () => {
    setCount(count + 1);
  };

  return (
    <View style={styles.container}>
      <Text style={styles.paragraph}>
        {`Curr count: ${count}`}
      </Text>
      <Text style={styles.paragraph}>
        {`Prev count: ${previousCount}`}
      </Text>
      <Button onClick={handleClick}/>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    backgroundColor: '#ecf0f1',
    padding: 8,
  },
  paragraph: {
    margin: 24,
    fontSize: 18,
    fontWeight: 'bold',
    textAlign: 'center',
  },
});


// Yes! Your understanding is correct. Let me refine your points into interview-ready notes.

// ## **React Hooks – Key takeaways**

// 1. **useState**
//    - Updating state triggers a component re-render (if the new value differs from the previous value).
// 2. **useRef**
//    - Updating `ref.current` does NOT trigger a re-render.
//    - However, the value is updated immediately and persists across renders.
// 3. **useRef in useEffect dependencies**
//    - Changing `ref.current` alone does NOT trigger `useEffect`.
//    - React does not automatically track changes to `ref.current`.
// 4. **useRef + useState together**
//    - Updating `ref.current` alone → no re-render.
//    - Updating state → triggers a re-render.
//    - During that render, React checks the `useEffect` dependencies.
//    - If the value of `ref.current` has changed, the effect executes after the commit.

// ### **Visualize the last point**

// ```
// const [count, setCount] = useState(0);
// const ref = useRef(0);

// useEffect(() => {
//   console.log("Effect executed");
// }, [ref.current]);

// const handleClick = () => {
//   ref.current++;
//   setCount(prev => prev + 1);
// };
// ```