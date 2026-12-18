# Window Playing VII · Hulkbuster

Open [Hulkbuster-studio.blend](Hulkbuster-studio.blend) in Blender 5.3. The studio version adjusts the hand size, resting arm position, toe angles, pilot scale and lighting. [Hulkbuster.blend](Hulkbuster.blend) preserves the initial proportions.

| Studio | Articulation |
| --- | --- |
| ![Rest pose](previews/hero.jpg) | ![Joint check](previews/articulation.jpg) |
| ![Helmet](previews/helmet.jpg) | ![Cockpit](previews/cockpit.jpg) |
| ![Front](previews/front.jpg) | ![Back](previews/back.jpg) |

## Pose the figure

Select the **HULKBUSTER** armature in the Outliner. Under Object Properties, expand Custom Properties. Sliders run from 0 to 1.

| Property | Motion |
| --- | --- |
| Cockpit | Raises the collars and helmet and swings the chest panels out to expose the Mark 43 upper body. |
| Guard.L / Guard.R | Slides the corresponding forearm cover toward the elbow. |
| Fist.L / Fist.R | Curls the fingers and brings the thumb in. |

Enable viewport overlays, select the armature and enter Pose Mode for the shoulders, upper arms, elbows, wrists, spine, hips, knees, ankles and toes. The knee covers follow the knees. The pilot can turn his head. Use F12 for the studio view.

## Rebuild or render

Run from a clean folder containing copies of the four scripts. The build command writes a new base file. The fit command expects a free destination name. To render the existing studio scene, use only the last command.

```sh
blender -b --python-exit-code 1 -P build.py -- save
blender -b Hulkbuster.blend --python-exit-code 1 -P studio_fit.py
blender -b Hulkbuster-studio.blend --python-exit-code 1 -P check.py
blender -b Hulkbuster-studio.blend --python-exit-code 1 -P review.py
```

The check script exercises both knee followers, finger curls and guard slides and reports 11 cockpit positions without saving over the scene. The review script checks the hatch, pilot and selected joint motions and writes six PNGs into `renders/`. These are visual posing controls. Extreme poses can overlap armor. No web interaction is included.
