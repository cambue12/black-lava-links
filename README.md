# Black Lava Links

A browser golf race for one to eight players: five courses, 54 holes. Seaside lava, a snowy fjord, a red canyon, neon rooftops and floating islands.

## Play
    npm install
    npm run build
    npm start            # http://localhost:8080

Friends on the same network open your address. `render.yaml` deploys it to Render; any Node host works. `dist/index.html` also runs on its own (solo and pass-and-play; online rooms need the server or the shared page).

## Keys
A/D aim, hold Space for power, W/S club. On foot: WASD run, Space jump, F bump, E item, R cart, X step away, M map, T emotes. Touch and gamepads work too.

## Tests
| Command | What it does |
|---|---|
| `npm test` | Ball flight, 18-hole matches at three levels, random button mashing in every mode |
| `npm run test:play` | Plays 18 holes through the real client |
| `npm run test:modes` | Every mode and swing setting |
| `npm run test:net` | Three clients through the server at 150 ms lag: drop, rejoin, host leaves |
| `npm run test:phone` | Real taps and drags at three iPhone sizes |
| `node tools/safari.mjs` | Plays holes in WebKit, Safari's engine (needs webkit2gtk-driver and xvfb) |
| `npm run test:room` | The same over the shared page's rooms, under a strict page policy |

The browser tests expect Chrome at `/usr/bin/google-chrome`.

## Where things are
| Folder | What is in it |
|---|---|
| `src/sim` | Rules, ball physics, holes, computer golfers. No drawing, same on server and client |
| `src/client` | View, controls, menus, sound |
| `src/net`, `server` | Prediction, rooms, standalone server |
| `tools` | Golfer and prop building (Blender/Python), build and tests |
| `blender` | Editable golfers |

## Rebuild the golfers
Python 3.13 with bpy numpy scipy scikit-image numba fast-simplification cairocffi pillow:
`bash tools/all.sh nalu kimo theo mika`, `bash tools/bake.sh nalu kimo theo mika`, `python tools/props.py`, `node tools/lod.mjs`, `node tools/pack.mjs`.

## Tuning
Items: `WEIGHT` in `src/sim/game.ts`. Wind effect and cup: top of `src/sim/ball.ts`. Bar speed: `FILL` in `src/client/main.ts`. Computer golfers: `src/sim/bots.ts`.

## The hit

`src/client/power.ts` holds everything seen at contact: the charge, the freeze, the burst, the shock rings and the burning ball. `Sound.smash` in `src/client/audio.ts` is what you hear. All of it scales with power and strike quality, is picture and sound only, and is toned down by the Less motion setting. `node tools/hitshot.mjs <hole>` films one shot frame by frame.

## Minigolf

`src/sim/pieces.ts` holds the shape of every track piece and the list of cards; `src/sim/mini.ts` is the referee (pick, build, race, scores), the ball physics, the traps and the computer players. `src/client/minimodels.ts` draws the pieces from those same shapes, and `src/client/minigolf.ts` runs the camera, controls and screens. To add a track piece, add it to `TR` and `CARDS` in `pieces.ts`; to add a trap, add a card, a case in `Track.step` and a model in `trapMesh`.

Checks: `node tools/test.mjs mini`, `node tools/mini.mjs` (a match on autopilot with pictures), `node tools/minitap.mjs` (finger taps), `node tools/mininet.mjs 75` (three people with delay, one leaves, one joins late), `node tools/minisafari.mjs`. `node tools/test.mjs net` hits normal golf shots over bad connections: none may jump back or go uncounted.
