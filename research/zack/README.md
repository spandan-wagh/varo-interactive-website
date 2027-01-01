# Zack Looks Up
### Procedural gaze and eyelid animation for a MetaHuman

[Watch the 5.3 second take](media/gaze.mp4) · [Inspect the blink at quarter speed](media/blink.mp4) · [Technical note](Technical-note.md)

![The upward glance in the Unreal render](media/glance.jpg)

Zack looks down at an implied line of text, briefly meets the viewer’s direction and returns to the line. The camera, lighting and head stay fixed. The motion is scripted. This is an early animation prototype for future work on believable virtual characters.

## Files and playback

Open [Recognition](https://varointeractive.tech/research/recognition.html) to see both clips, the frame guide and the implementation notes. The clips work without Unreal. The source uses Unreal Engine 5.8.1 with MetaHuman Creator Core Data installed locally. The Orlando preset, face rig and engine assets come from that installation.

1. Open `MetaHumanEyes.uproject` in UE 5.8. Keep the untitled startup level open.
2. Run **Tools → Execute Python Script → Scripts/BuildTake.py**. This creates an animation with the prefix `AS_Zack_EyeStudy_Edit` under **Content → Eyes**.
3. Select that animation in the Content Browser before running `Scripts/Preview.py` from the same menu. The preview actor and lights are temporary. Allow time for the hair and materials to load. Close the untitled level without saving when finished.
4. Edit `TARGETS` or `BLINKS` in [eye_motion.py](Scripts/eye_motion.py) and repeat steps 2–3 to make another take.

The rendered clips were produced with Unreal’s offscreen editor. This source distribution omits binary Unreal assets. The build and interactive preview scripts have not been checked together in a clean installation. The first setup run hit a cache failure. The completed captures came from a new session on a separate drive.

## Credits

Character and facial rig from Epic Games’ MetaHuman Creator. The gaze targets, blink timing, scripting and documentation were developed with OpenAI Codex assistance. [MetaHuman licensing](https://www.metahuman.com/en-US/license) · [Unreal Engine terms](https://www.unrealengine.com/eula/unreal)
