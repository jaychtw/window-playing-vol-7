# Window Playing VII · Hulkbuster

This branch is for model review. The Blender source scene is still on the modeling Mac, pending transfer. The scripts here require that scene. They cannot generate it from scratch.

## Working with the figure

Select **HULKBUSTER | Pose controls** in the Outliner. In Object Properties, expand Custom Properties. Use the sliders from 0 through 1.

| Property | Motion |
| --- | --- |
| Cockpit | Raises both collar sections, lifts the helmet and swings the two breastplates out to expose Mark 43. |
| Guard.L / Guard.R | Slides the gold forearm cover toward the elbow. |
| Fist.L / Fist.R | Curls the fingers and brings the thumb in. |

For posing, enable viewport overlays and enter Pose Mode on the armature. The shoulder, pauldron, elbow, wrist, spine, hip, knee, ankle and toe bones rotate rigid assemblies. The knee cover follows the knee. The Mark 43 head can turn inside the open shell. The pilot is an upper-body insert.

## Review scripts

These two scripts are pending a Blender test. Both require the local scene. Use Blender 5.3 in background mode with the scene loaded before the Python script.

```sh
blender -b Hulkbuster.blend --python-exit-code 1 -P studio_fit.py
blender -b Hulkbuster-studio.blend --python-exit-code 1 -P review.py
```

The first script preserves the original scene and saves a separate copy with larger hands, a narrower arm stance, slight toe turnout and a curved studio backdrop. The second checks the opening and closing motions, the pilot position and selected limb controls, then renders six views under `renders/`. It leaves the on-disk scene in the rest pose. Use an empty renders folder to avoid replacing previous images.

The rig is designed for visual posing. The checks do not measure collision clearance or validate the range of every joint. No web controls have been implemented.
