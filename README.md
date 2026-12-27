# Black Lava Links

A browser golf race for one to eight players: five courses, 54 holes. Seaside lava, a snowy fjord, a red canyon, neon rooftops and floating islands.

## Play
    npm install
    npm run build
    npm start            # http://localhost:8080

Friends on the same network open your address. `render.yaml` deploys it to Render; any Node host works. `dist/index.html` also runs on its own (solo and pass-and-play; online rooms need the server or the shared page).

## Keys
A/D aim, hold Space for power, W/S club. On foot: WASD run, Space jump, F bump, E item, R cart (or turn into a seagull once you are in), X step away, M map, T emotes. Touch and gamepads work too.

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

## Seagulls
In races, teams and knockout, a golfer whose ball is in can press R (or Fly) and turn into a seagull until the hole ends. Space drops, F dashes, R lands. A direct hit covers the target's view and shakes their power bar for a moment; it never moves a ball or costs a stroke, and the same person is safe for seven seconds after. Balls and coconuts knock seagulls out of the sky. Rules are in `src/sim/game.ts` (`fly`, `soar`, `rain`, `splat`), the bird is sculpted by `python tools/cast/gull.py` and moved by `src/client/gull.ts`. `Rules.gulls: false` turns it off.

## The golfers
All 36 are in `tools/cast`: `stars.py` (the first four), `humans.py`, `animals.py`, `robots.py`, `odd.py`. Each is a short Python function that adds shapes, colours and a drawn face to one of four skeletons, so every swing, run and cheer works for all of them.

- Change or add one: edit its function, then `python tools/cast/make.py <id>` (needs Blender's `bpy`, numpy and scikit-image). It writes `public/cast/<id>.bin` and the list in `src/sim/cast.ts`.
- New pictures for the menus: `node tools/faces.mjs`.
- A golfer's place in the list is what travels over the network. Reload every open page after changing the order.
- The four skeletons and their moves are `public/pack/*.rig`, taken from `tools/rigs/*.glb` by `node tools/rigs.mjs`. The older notes below rebuild those source files; copy `<id>_0.glb` and `<id>.json` from `public/pack` to `tools/rigs/<id>.glb` and `.json` afterwards.

## Rebuild the skeletons and moves
Python 3.13 with bpy numpy scipy scikit-image numba fast-simplification cairocffi pillow:
`bash tools/all.sh nalu kimo theo mika`, `bash tools/bake.sh nalu kimo theo mika`, `python tools/props.py`, `node tools/lod.mjs`, `node tools/pack.mjs`.

## Tuning
Items: `WEIGHT` in `src/sim/game.ts`. Wind effect and cup: top of `src/sim/ball.ts`. Bar speed: `FILL` in `src/client/main.ts`. Computer golfers: `src/sim/bots.ts`.

## The hit

`src/client/power.ts` holds everything seen at contact: the charge, the freeze, the burst, the shock rings and the burning ball. `Sound.smash` in `src/client/audio.ts` is what you hear. All of it scales with power and strike quality, is picture and sound only, and is toned down by the Less motion setting. `node tools/hitshot.mjs <hole>` films one shot frame by frame.

## Minigolf

`src/sim/pieces.ts` holds the shape of every track piece and the list of cards; `src/sim/mini.ts` is the referee (pick, build, race, scores), the ball physics, the traps and the computer players. `src/client/minimodels.ts` draws the pieces from those same shapes, and `src/client/minigolf.ts` runs the camera, controls and screens. To add a track piece, add it to `TR` and `CARDS` in `pieces.ts`; to add a trap, add a card, a case in `Track.step` and a model in `trapMesh`.

Checks: `node tools/test.mjs mini`, `node tools/mini.mjs` (a match on autopilot with pictures), `node tools/minitap.mjs` (finger taps), `node tools/mininet.mjs 75` (three people with delay, one leaves, one joins late), `node tools/minisafari.mjs`. `node tools/test.mjs net` hits normal golf shots over bad connections: none may jump back or go uncounted.

## Bags and gear

`src/client/gear.ts` is the list of club styles, bags, head covers and charms. All but charms are free, from a gear box, or by a feat in `src/client/save.ts`. `src/client/bagmodels.ts` builds every one of them from shapes; `src/client/bagpage.ts` is the page where you look at and dress your bag. A gear box comes after your first hole, then every four holes, and for match wins, daily goals and new levels. A box always holds something you do not have. Bags, covers and club styles are for looks only. To add a piece, add it to the end of its list (at most 32 in a list) and give it a case in `bagmodels.ts`.

`node tools/page.mjs src/bagshot.ts out.png 1600 1000 views.json` draws picture sheets of all of it.

## Charm powers

`src/sim/charms.ts` holds what every charm does at levels 1, 2 and 3; the rules, each player's prediction and the words on the bag page all read that one table. `WORK` in `src/client/save.ts` holds the challenge for each charm and the three counts. Charms are earned by their challenge, not from boxes. Powers never apply to computer golfers, minigolf or the daily hole, and `rules.charms: false` (the Charm powers switch) turns them off for a room.

`node tools/test.mjs charms` checks every power against its words. `node tools/charmpace.mjs 0` plays 15 holes and prints how fast each challenge moves; aim for level 1 in 12 to 25 holes and level 3 in 100 to 170.

## The secret club
`src/sim/ace.ts` names it. The flight is `aceAt` in `src/sim/ball.ts`: it depends only on where the ball was, which way it was struck and how long ago, so every screen draws the same one. `smite` in `src/sim/game.ts` knocks everyone else down. The look is `src/client/gold.ts`. It opens with a code (stored only as a fingerprint) or by earning every award, winning every Tour cup and making birdie on all 54 holes. A round with a club that came from a code moves no XP, awards, cups, charms or records.

`node tools/test.mjs ace` swings it at every pin on every hole. `node tools/acenet.mjs 75` has a guest use it online with lag.
