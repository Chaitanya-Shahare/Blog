---
title: "How to use Context API With Custom Hook React"
date: 2024-10-16T20:21:32+05:30
description: "Guide to use Context API with custom hook in React"
draft: false
subtitle: ""
header_img: "/black-background.jpg"
images:
- default_opengraph.png
toc: true
tags: ["reactjs"]
categories: []
series: []
comment: true
---

Context API is a way to pass data through the component tree without having to pass props down manually at every level. It is a way to share values like these between components without having to explicitly pass a prop through every level of the tree.

In this article, we will see how to use Context API with a custom hook in React to manage the color mode of the application. Custom hooks make it easy to use context in a component.

## Basic Example

### Step 1: Create Context, Provider & Custom Hook

`src/context/ColorModeContext.js`
```jsx
// context
const ColorModeContext = React.createContext('light');

// provider
export const ColorModeProvider = ColorModeContext.Provider;

// custom hook
export const useColorMode = () => {
	const colorMode = useContext(ColorModeContext);
	return colorMode;
}
```

### Step 2: Wrap the app with the provider

```jsx
import { ColorModeProvider } from "./context/ColorModeContext"

export default function App() {
	return (
		<ColorModeProvider>
			<div>
				// components
			</div>
		</ColorModeProvider>
	);
}
```

### Step 3: Use `useColorMode` hook in you component

```js
import { useColorMode } from './context/ColorModeContext';

export default function () {
	const colorMode = useColorMode();
	
	return <p> The Color mode is: {colorMode} </p>
}
```

## Complex Example: setter function for color mode

### Step 1: Create Context, Provider & Custom Hook

`src/context/ColorModeContext.js`
```jsx
// context
const ColorModeContext = React.createContext();

// provider
export const ColorModeProvider({ children }) {
	const [colorMode, setColorMode] = useState('light');
	
	return (
		<ColorModeContext.Provider value={{ colorMode, update: setColorMode}}>
			{children}
		</ColorModeContext.Provider>
	);
}

// custom hook
export const useColorMode = () => {
	const { colorMode, update } = useContext(ColorModeContext);
	return { colorMode, update };
}
```

### Step 2: Wrap the app with the provider

```jsx
import { ColorModeProvider } from "./context/ColorModeContext"

export default function App() {
	return (
		<ColorModeProvider>
			<div>
				// components
			</div>
		</ColorModeProvider>
	);
}
```

### Step 3: Use `useColorMode()` hook in a component

```jsx
export default function() {
	const { colorMode, update } = useColorMode();
	const otherColorMode = colorMode === "light" ? "dark" : "light";
	
	return (
		<div>
			<p>The color mode is: {colorMode}</p>
			
			<button 
				onClick={() => {
					update(otherColorMode);
				}}
			>
				Set color mode to {otherColorMode}
			</button>
		</div>
	);
}
```

That's it! You have successfully implemented the Context API with a custom hook in React.

## Resources

- https://www.johno.com/using-react-context-with-a-custom-hook