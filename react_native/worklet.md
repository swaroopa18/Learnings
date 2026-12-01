How to Explain Worklets in an Interview (1-Minute Script)

Interviewer: "What is a worklet in React Native and what are its use cases?"

You:

*"In React Native, JavaScript runs on a separate thread from the native UI rendering thread. If complex gesture math or animations run on the JS thread, any heavy JavaScript task can cause frame drops and noticeable lag.

A Worklet is a small JavaScript function marked with the 'worklet' directive that Babel compiles to run directly on the native UI thread inside a secondary Hermes runtime.

In our project, we used worklets for three main use cases:

Gesture Math: In our rotary dial component (circle.ts), we used worklets to calculate continuous degree rotation and snap targets at 60 FPS without touching the JS bridge.
Multi-Touch Gestures: In our modal-image-viewer.tsx, pinch-to-zoom and drag-to-dismiss transformations run purely on the UI thread.
Micro-Animations: In our wellness bar charts (bar-graph-item.tsx), we drove height interpolations using shared values and worklets so charts animate without triggering React re-renders.

Whenever an animation finishes on the UI thread and we need to update React state or router navigation, we use runOnJS to safely call back into the JavaScript thread."*