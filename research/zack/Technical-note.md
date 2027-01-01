# Zack Looks Up
## Procedural gaze and eyelid animation for a MetaHuman

**Technical note · Zack edition · Unreal Engine 5.8.1**

Zack uses an in-memory nose adjustment and brown hair. The controller measures targets from the midpoint of his eyes. The landmark offsets are specific to Orlando in 5.8.1.

### Design question

How can a silent character shift attention from a reading task to a nearby viewer and back while the head remains still? This prototype isolates the eyes so an animator can inspect how the upper lid follows the iris, and whether the blink interrupts the intended glance.

### Method

The 5.3 second clip contains 318 frames at 60 fps. Zack’s face, lighting and camera are fixed. A list of target coordinates represents an implied line of text about 54 cm in front of the eyes and a viewer about 85 cm away. The face rig supplies the geometry. Each eye aims at the same target from a different origin, using an approximate 6.03 cm separation measured between Zack’s eye joints.

The script interpolates between targets with a quintic easing function, calculates yaw and pitch separately for each eye, and converts angles into normalized MetaHuman look controls. Unreal’s facial post process supplies the associated lid movement. Small changes to the Relax controls follow the upward shift. Blink curves run separately, with 5 frames for closing, 1.1 frames at closure and 9.6 frames for reopening. The fractional values specify the continuous timing curve sampled at 60 Hz.

### What to inspect

| Frames | Action | What to watch |
| --- | --- | --- |
| 0–77 | Reading | The eyes stop between short shifts across the line. |
| 78–83 | Looking up | Watch the upper lid rise with the iris. |
| 84–192 | Looking toward the viewer | Small changes in fixation break up the hold. This is where the performance can still feel stiff. |
| 193–198 | Returning | The gaze drops near its previous reading position. |
| 233–249 | Changing lines | A single blink overlaps the return to the start of the line. The eyelids reopen more slowly than they close. |

### Evidence and limits

The [full take](media/gaze.mp4) and [slowed blink](media/blink.mp4) document what the rig rendered. The timings are authored choices. Guitton, Simard and Codère found differences between blinking and lid motion during vertical gaze shifts, with faster peak closing than opening velocity in blinks. [Their study](https://pubmed.ncbi.nlm.nih.gov/1748560/) motivated separate controls. [A study of blinking during reading](https://pubmed.ncbi.nlm.nih.gov/36763349/) motivated keeping blinks sparse. Neither paper specifies this take’s timing.

One character and one camera angle limit the demonstration. No participant ratings, eye tracking, headset input, memory conditions or physiological measurements were collected. The 60 fps figure describes the exported video. Runtime frame time was not measured.

### Proposed AR/VR comparison

In a future headset version, move the viewer laterally while the character reads. Compare a fixed gaze destination with a target updated from the headset position when the glance begins. Keep the head, blink, lighting and timing identical. First record angular aim error and the time from the target update to the first rendered eye movement. A later perceptual study could ask whether viewers can tell when the character is looking at them and how believable the return to reading feels.

### Provenance

Epic Games provided the MetaHuman Orlando preset and facial rig. OpenAI Codex assisted with implementation, rendering and documentation. This technical note describes an engineering prototype and has not undergone peer review.
