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
import ReactDOM from "react-dom/client";

const heading = React.createElement("h1", { id: "heading" }, "Hello world");

/* JSX is not html inside javascript, **it html like syntax**
  when it is executed it will convert into javascript object, it is similar representation of react.createelemtnt
 - JS engine dont understand this, JS engine understand ecmascript
 - Then how will browser is displaying?
 - It is transpiled(converting jsx into language which browser undestands) before this jsx goes to js engine.
 - Transpiling is done by parcel, but is just a manager, which assign transpiling job to babel

 JSX Element => Babel transpiles into React.createElement => ReactElement - JS object => HTMLElement(render)

1. Automatic Escaping: React automatically escapes special HTML characters (<, >, etc.) when rendering dynamic values using {} in JSX.
2. API Response Protection: Even if an API returns malicious HTML or JavaScript, React renders it as plain text rather than executing it.
3. XSS Protection: React's default rendering helps prevent common Cross-Site Scripting (XSS) attacks by treating dynamic content as text.
4. Security Exception: Using dangerouslySetInnerHTML bypasses React's default escaping and can introduce XSS vulnerabilities if the HTML is not sanitized.
*/
const jsxHeading = (
  <h1 id="heading" className="head" tabIndex="1">
    Hello
  </h1>
);

const Header = () => {
  return (
    <div className="header">
      <div className="logo-container">
        <img
          className="logo"
          src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQq_ADfR3Rj9bChsD6JGjhn6wwT9acljmhtunOs56kuaw&s=10"
        />
      </div>
      <div className="nav-items">
        <ul>
          <li>Home</li>
          <li>About</li>
          <li>Contact</li>
        </ul>
      </div>
    </div>
  );
};

const RestaurantCard = ({ resName, cuisine, rating, deliveryMin, logoUrl }) => {
  return (
    <div className="res-card">
      <img className="res-logo" src={logoUrl} />
      <h3>{resName}</h3>
      <h4>{cuisine}</h4>
      <h4>{`${rating} stars`}</h4>
      <h4>{`${deliveryMin} min`}</h4>
    </div>
  );
};

const Body = () => {
  return (
    <div className="body">
      <div className="search"> Search </div>

      <div className="res-container">
        <RestaurantCard
          logoUrl="https://www.cubesnjuliennes.com/wp-content/uploads/2020/07/Chicken-Biryani-Recipe.jpg"
          resName="Meghana Foods"
          cuisine="Biryani, North Indian, Asian"
          rating={4.4}
          deliveryMin={38}
        />
        <RestaurantCard
          logoUrl="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ55l5zb6ujTCPjC7OVLxGQQLF3pqnZrt9yB8aEA1oDKg&s=10"
          resName="KFC"
          cuisine="Burger, Fast food"
          rating={4.5}
          deliveryMin={60}
        />
      </div>
    </div>
  );
};

const AppLayout = () => {
  return (
    <div className="app">
      <Header />
      <Body />
    </div>
  );
};

const root = ReactDOM.createRoot(document.getElementById("root"));

root.render(<AppLayout />);
