# Course notes

What each hole takes from the real course, and what was made up. Pars and yardages (Hualālai set) come from the build prompt. One on-screen yard is 0.366 m of game ground, so a hole takes 15 to 60 seconds to run.

| Hole | From the real hole | Where from | Invented for the game |
|---|---|---|---|
| 1 Aloha Drive | Wide, friendly opener that plays up to a lava flow, bunkers both sides | Prompt | Boost strip, houses |
| 2 The Sleeping Moʻo | Lava mound in the fairway, uphill approach, bunkers left | Prompt | Ramp over the mound |
| 3 Ocean Slide | Raised tee, downhill to the ocean, narrow green that slants away | Prompt | Two boost strips, houses |
| 4 Two Moons | Reachable par 5, double green shared with 8 | Prompt | Boost strip; the wrong cup spits your ball out |
| 5 Kick the Bank | Water right, hill on the left feeds the middle | Web and prompt | Exact hill height |
| 6 Hidden Elbow | Dogleg right, sand by the green, long is trouble | Web and prompt | Size of the lava on the corner, steam vent |
| 7 Needle and Thread | Lava juts in to a gap about 20 yards wide, open green | Web and prompt | Launch pad in the gap, boost strip |
| 8 Long Moon | Long, downhill, bunker left, falls away right | Prompt | Boost strip |
| 9 The Long Straight | Long, straight, narrows to the green, often into the wind | Web | Sprinklers, houses, bunker spacing |
| 10 Right, Then Left | Right, then left; lava and bunkers short-left; wide shallow green | Prompt | Steam vent, boost strip |
| 11 Ring the Gong | Partly blind approach to a raised green | Prompt | The gong and its free item |
| 12 Doughnut | Bunker inside a large green, lava left, lava islands in the front bunker | Prompt | Falling coconuts |
| 13 Black Coast | Sweeps right, lava all down the right, bunkers across the middle | Web and prompt | Steam vent, falling coconuts |
| 14 Long Black | Uphill, lava the full length of the left | Prompt | Two boost strips, carts |
| 15 Stepping Stones | Big bend left, lava rocks mid-fairway, bunkers right | Web and prompt | Launch pad, exact rock layout |
| 16 Into the Trades | Bends right to the ocean, into the wind, bunkers right | Web and prompt | Boost strip |
| 17 Kahakai | Raised tee, carved lava, long bunker, surf behind | Web, prompt and scene picture | The wave that washes the back edge |
| 18 Lagoon Home | Tee by the lagoon, bends left round stacked bunkers | Web and prompt | House positions, carts |

Green slopes, contours, pin positions, elevations and wind strengths are estimates everywhere. Anyone who knows the course can correct a hole in `src/sim/holes.ts`: all positions are in yards from the tee.

Web sources: golfpass.com, breakingeighty.com, golfcoursegurus.com, midwestgolfingmagazine.com, top100golfcourses.com. No resort, tour or designer name appears in the game.

## The other six courses

Frostbite Fjord (holes 19 to 27), Red Canyon (28 to 36), Neon Rooftops (37 to 45), Cloud Nine (46 to 54), Stormbreak (55 to 63) and The Furnace (64 to 72) are entirely made up. No real course, and no other game's course, was used as a model.

| Course | What is different underfoot | What stands on it |
|---|---|---|
| Frostbite Fjord | Ice hardly slows a ball, and golfers slide on it | Boost strips, steam vents, cannons |
| Red Canyon | Canyons that cost a stroke, one bridge over each; red rock kicks balls | Cannons, dust devils, a windmill, a bounce pad |
| Neon Rooftops | Roof edges are the boundary; long drops between buildings | Portals, bounce pads, boost strips, windmills |
| Cloud Nine | Low gravity for balls and golfers; clouds bounce. Club distances stay as printed | Bounce pads, a cannon, a portal, windmills |
| Stormbreak (Hard) | Grass stacks about half as wide, sea all round, up to twice the wind | Blowers, stone fists, bumpers, a lighthouse |
| The Furnace (Extreme) | Narrow ledges over magma, which costs a stroke like water | Stone fists in rows, bumpers, blowers, vents |

In the code, a hole's `n` is its number across all courses and `no` is the number shown to players. Positions written `s, l` are yards along the hole and yards right of its centre line.

## Minigolf

The build-then-race idea was asked for as "similar to Make Way". The idea of picking pieces and building the course between rounds is shared; every piece, trap, name, model, picture, rule number and screen here was made for this game. Pieces, traps and scoring are invented: 5, 3, 2 then 1 point for finishing, 2 for the fewest hits, 1 (up to 3 a round) for each rival knocked off by your trap or ball. After four falls or nine putts with no progress a player is lifted past the obstacle.

## Bags and gear

Every bag, head cover, charm and club style was made up for this game and is built in code. None copies a real maker's product, logo or pattern.

## Golfers
All 36 golfers and their one-line descriptions are invented. They look different and stand at slightly different heights, but they all run, hit and get bumped exactly the same. Computer golfers are picked from the ones nobody in the match is using, always with a mix of people, animals, robots and oddballs.

The Golden Ace and the seven legendary charms (Phoenix feather, Thunder hammer, Eagle eye, Rocket, Black hole, Treasure chest, Frozen hourglass) were invented for this game and are built in code.

## Items, tokens and missions
All twenty items, the six mythic charms (Dragon heart, Falling comet, Endless ring, Storm crown, Guardian pearl, Golden touch), the three kinds of box, their odds, the eighteen mission chapters and the Impossible rivals were invented for this game. Poi is a Hawaiian taro dish; here it is only something sticky to step in.
