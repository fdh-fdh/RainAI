# RainAI Interactive Website

This branch contains RainAI's interactive Hackathon presentation website:

```text
feature/rainai-interactive-site
```

The website uses full-screen scrolling chapters and minimal copy to introduce the RainAI concept, climate scenarios, water allocation, system architecture, RainPoints, project impact, and team.

Repository: [fdh-fdh/RainAI](https://github.com/fdh-fdh/RainAI/)

## Run Locally

For the first run:

```bash
cd /Users/donghaofang/Desktop/Hackathon/RainAI/website
npm install
npm run dev
```

Then open the following address in your browser:

```text
http://127.0.0.1:5173/
```

Server information:

- IP address: `127.0.0.1`
- Port: `5173`
- Stop the server: press `Ctrl + C` in the terminal
- Future runs: enter the `website` directory and run `npm run dev`
- Run `npm install` again only when the dependencies change

If port `5173` is already in use, Vite will automatically choose another port. Use the `Local` address shown in the terminal.

## Website Structure

The website contains seven full-screen chapters:

1. **Home:** The visual introduction to RainAI and community water sharing.
2. **Concept:** Introduces the product logic through `Predict → Prioritize → Allocate`.
3. **Engine:** Switch between Normal, Drought, and Storm scenarios to explore supply, demand, risk, WPI, and allocation results.
4. **System:** A real interactive architecture graph that users can pan, zoom, and explore.
5. **RainPoints:** Adjust the contributed water volume, verify the contribution, and calculate reward points dynamically.
6. **Impact:** Presents RainAI's potential community value.
7. **Team:** Displays the team name `stangers`, members, and GitHub link.

## Frontend Architecture

```text
Vite
  └── React application
        ├── Full-screen chapter navigation
        ├── Climate scenario state
        ├── Allocation visualization
        ├── Interactive system graph
        ├── RainPoints calculator
        └── Responsive desktop/mobile layout
```

### Application State

The current Demo uses local React state and does not require a backend:

- `scenarioKey`: currently selected climate scenario
- `contribution`: water volume contributed by the user
- `verified`: whether the contribution has been verified
- `activeSection`: currently visible scrolling chapter
- `menuOpen`: mobile navigation state

### Interactive System Architecture

The System chapter uses `@xyflow/react` instead of a static architecture image. It represents the following flow:

```text
Weather / Water / Community / Policy
                    ↓
Scenario / Supply / Demand / WPI
                    ↓
          Allocation Optimizer
                    ↓
Allocation Plan → LLM Agent → Dashboard
                    ↓
Contribution → Sensor Check → RainPoints
                    ↓
             Water State Feedback
```

Supported interactions:

- Pan the canvas with the mouse
- Zoom with the scroll wheel
- Drag individual nodes
- Pan and zoom with touch controls on mobile
- Navigate using the overview minimap
- Use the zoom-in, zoom-out, and reset controls

### RainPoints

RainPoints are calculated immediately in the browser:

```text
RainPoints = contribution / 10 × scarcity multiplier
```

Each climate scenario uses a different multiplier to demonstrate dynamic incentives.

## Technology Stack

- React 19
- Vite 6
- React Flow / `@xyflow/react`
- Native CSS
- Playwright for demonstrations and visual checks

## Project Structure

```text
RainAI/
├── README.md
├── assets/
│   ├── CoverPic2.png
│   └── rainai-system-overview.png
└── website/
    ├── public/assets/          # Static images used by the website
    ├── scripts/
    │   └── capture-demo.mjs   # Automated interaction and screenshot script
    ├── src/
    │   ├── App.jsx            # Page content, interaction state, and graph data
    │   ├── main.jsx           # React entry point
    │   └── styles.css         # Visual styles and responsive rules
    ├── demo/                  # Playwright demonstration screenshots
    ├── design-qa.md           # Visual and interaction QA results
    ├── index.html
    ├── package.json
    ├── package-lock.json
    └── vite.config.mjs
```

## Maintenance Guide

### Modify Scenario Data

Edit the following constant in `website/src/App.jsx`:

```js
const SCENARIOS = { ... }
```

Each scenario contains:

- `supply`
- `demand`
- `risk`
- `multiplier`
- `allocations`

### Modify the System Architecture Graph

Edit the following constants in `website/src/App.jsx`:

```js
const ARCHITECTURE_NODES = [ ... ]
const ARCHITECTURE_EDGES = [ ... ]
```

- Modify node names, descriptions, types, and coordinates in `ARCHITECTURE_NODES`.
- Modify relationships between nodes in `ARCHITECTURE_EDGES`.
- A node's `position.x` and `position.y` values control its initial position.
- The `tone` property controls the node's visual role.

### Modify Page Copy and Team Members

Edit `website/src/App.jsx`:

- Search for `Member 01` through `Member 04` and replace them with the real team member names.
- Search around the `Team stangers` section to adjust the team presentation.
- The GitHub URL is already set to `https://github.com/fdh-fdh/RainAI/`.

### Modify Colors and Layout

Edit `website/src/styles.css`.

Global colors are defined at the top of the file:

```css
:root {
  --forest: #073f35;
  --mint: #a8c8b2;
  --water: #8db7b0;
  --ivory: #f3f0e8;
}
```

Mobile layout rules are located inside:

```css
@media (max-width: 900px) { ... }
```

Always check both desktop and mobile layouts after changing the styles.

### Modify the Home Image

Website assets are stored in:

```text
website/public/assets/
```

When replacing an asset, keep its existing filename when possible. If the filename changes, update the corresponding image path in `App.jsx`.

## Common Commands

Run these commands from the `website` directory:

```bash
# Start the development server
npm run dev

# Validate the production build
npm run build

# Preview the production build locally
npm run preview

# Run the main interactions and generate desktop/mobile screenshots
npm run demo:capture
```

The production build is written to:

```text
website/dist/
```

## Validation Workflow

After every change, run at least:

```bash
cd /Users/donghaofang/Desktop/Hackathon/RainAI/website
npm run build
```

For layout or interaction changes, also run:

```bash
npm run demo:capture
```

Then verify that:

- The desktop and mobile layouts both render correctly
- Navigation reaches every chapter
- All three climate scenarios can be selected
- The System architecture graph can be panned and zoomed
- RainPoints change with the contribution volume and scenario multiplier
- The footer GitHub link points to the correct repository

## Remaining Content to Add

- Replace `Member 01` through `Member 04` with the real team member names.
- Add an API service outside the React frontend if real models or data sources are required. The current version uses frontend-only Demo data.
