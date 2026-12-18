# Window Playing Vol. VII · Hulkbuster

Download **[Window-Playing-VII.html](Window-Playing-VII.html)** and open the saved file in a current WebGL browser. All assets are embedded. For the smaller, multi-file web edition, serve this directory with `python3 -m http.server 8717` and open [the game](http://localhost:8717/).

### Play

- **Actions** — Battle stance, boxing combo, hero landing, repulsor, Hulk smash and cockpit reveal. Pause on a favorite frame, switch to Pose and drag to take over. Use Loop for repeat playback. Select the open cockpit again to close it.
- **Pose** — Drag the armor or a joint marker. Use the joint menu and sliders for precise changes. L and R refer to the figure’s own sides. Copy a joint to the other side or reset just that joint.
- **Lights** — Toggle the eyes, reactor, palms, knees, back thrusters and Mark 43. Try dimming the studio or pulsing the lights. Rotate the figure to see the rear lamps.

Drag empty space to orbit. Pinch or scroll to zoom. Pan with two fingers, Shift-drag or the hand button. With the view focused, use the arrow keys, +, − and Home. The camera button saves a PNG without the controls. Sound starts muted. Select 繁中 for Traditional Chinese.

### Model and tests

The approved scene is in [studio/Hulkbuster-studio.blend](studio/Hulkbuster-studio.blend). Its 47 bone pivots drive the rigid parts in the browser. Mark 43 is an upper-body insert. Extreme manual poses can overlap armor.

Rebuild the web mesh with Blender 5.3, then regenerate the portable edition with Python 3.

```sh
blender -b studio/Hulkbuster-studio.blend --python-exit-code 1 -P studio/export.py
python3 studio/standalone.py
```

The three.js r128 distribution includes its MIT license. The browser requires WebGL and DecompressionStream. With Playwright and Chromium installed and the local server running, run `node tests/play.cjs` to exercise desktop and touch controls.
