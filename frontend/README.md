# Scamshield_frontend

This template should help get you started developing with Vue 3 in Vite.

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Vue (Official)](https://marketplace.visualstudio.com/items?itemName=Vue.volar) (and disable Vetur).

## Recommended Browser Setup

- Chromium-based browsers (Chrome, Edge, Brave, etc.):
  - [Vue.js devtools](https://chromewebstore.google.com/detail/vuejs-devtools/nhdogjmejiglipccpnnnanhbledajbpd) 
  - [Turn on Custom Object Formatter in Chrome DevTools](http://bit.ly/object-formatters)
- Firefox:
  - [Vue.js devtools](https://addons.mozilla.org/en-US/firefox/addon/vue-js-devtools/)
  - [Turn on Custom Object Formatter in Firefox DevTools](https://fxdx.dev/firefox-devtools-custom-object-formatters/)

## Customize configuration

See [Vite Configuration Reference](https://vite.dev/config/).

## Instructions
Since the backend service for AI-based scam detection is not yet integrated, the threshold values are simulated on the frontend to mimic real-time AI responses.

The getThreshold() function in CallScreen.vue toggles between predefined threshold values (0.29 → 0.39 → 0.49 → 0.59 → 0.69 → 0.79 → 0.89 → 0.99) every few seconds.

Each threshold value triggers corresponding flash alerts and mic state changes, exactly as the live backend would.

This simulation helps visualize and test the app’s behavior — including mic auto-disable, OTP masking prompts, and alert sequences — without needing an active backend.

Stay on the CallScreen.vue view while running the simulation, as the threshold updates and alerts are triggered only on this screen.

## Project Setup

```sh
npm install
```

### Compile and Hot-Reload for Development

```sh
npm run dev
```

### Compile and Minify for Production

```sh
npm run build
```
