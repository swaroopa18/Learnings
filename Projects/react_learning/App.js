// // create the react element, react is core library responsible for createing components, hooks and core logic
// // {} - give attributes to html, props are children and attributes
// const heading = React.createElement('h1', {id: 'heading'}, 'Hello world')
// const parent = React.createElement('div', {}, 
//     [React.createElement('h1', {key:'1'}, '1st child'), React.createElement('h1', {key:'2'}, '2nd child')]
// )

// console.log(heading)

// // reeact dom is responsible for atttaching react into browser. used to render the react components into html elements
// const root = ReactDOM.createRoot(document.getElementById('root'))

// //attaching react element to root element using react dom
// // Job is to take javascript object(react element object) and convert to html element which browser unders
// root.render(parent)

// /*
// - The challenge is that DOM updates can trigger expensive browser work.
//   React was designed to make UI updates more manageable and efficient by
//   introducing a layer between application state and the actual DOM.
// */


import React from "react";
import ReactDOM from 'react-dom/client'

const heading = React.createElement('h1', {id: 'heading'}, 'Hello world')

const root = ReactDOM.createRoot(document.getElementById('root'))

root.render(heading)