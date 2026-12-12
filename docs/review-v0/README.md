# v0 as it really looked (390x844, WebGL via SwiftShader)

Screenshots in this folder were taken before any change.

What works: the map renders, 3D buildings show at street zoom, the sea depth looks good, tests/sim.js passes with no style errors, idle frame rate is fine.

Broken or ugly:
1. Home: the bottom sheet covers half the screen and the tilted view puts empty beige land at the top. The city is a thin strip in the middle.
2. Landmark pins pile up into one unreadable cluster at city zoom (Vieux-Nice/Masséna). Pins also sit under the top bar.
3. Find it frames the whole lesson at city zoom: streets are 1-2 px wide, half the screen is sea, the target area is hidden under pins. Very hard to tap the right line on a phone.
4. Wrong answer: says "4.5 km north-east of your tap" but the camera does not show both the tap and the answer.
5. Buildings are a single height-based orange ramp: no real colours, all look the same.
6. No sky or fog: the horizon is flat beige. No terrain: Cimiez, Mont Boron and the Château are flat.
7. Data gaps from CLAUDE.md are visible: Cours Saleya is only a pin, no pedestrian streets, no tram or railway.
8. Home counts "seen of 1222" places, which is daunting and doesn't match the 10 core lessons.
9. The Outfit font comes from Google Fonts and is not credited.
