"""Run from Tools > Execute Python Script to create a new numbered take.
Edit eye_motion.py first. The supplied take is never overwritten.
"""
from pathlib import Path
import runpy
import unreal as u

lib = u.AnimationLibrary
sk = u.load_asset('/MetaHumanCharacter/Face/Face_Archetype_Skeleton')
if not sk:
    raise RuntimeError("Install MetaHuman Creator Core Data for Unreal Engine 5.8.")
motion = runpy.run_path(str(Path(__file__).with_name('eye_motion.py')))

def create_seq(name,frames,fps,curves):
    factory=u.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton",sk)
    a=u.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Eyes',u.AnimSequence,factory)
    if not a:
        raise RuntimeError("Could not create the animation")
    ctrl=a.controller
    ctrl.open_bracket(u.Text('Eye movement'),False)
    try:
        ctrl.set_frame_rate(u.FrameRate(fps,1),False)
        ctrl.set_number_of_frames(u.FrameNumber(frames),False)
        for k,keys in curves.items():
            n='CTRL_expressions_eye'+k
            lib.add_curve(a,n)
            lib.add_float_curve_keys(a,n,[float(fr)/fps for fr,v in keys],[float(v) for fr,v in keys])
    finally:
        ctrl.close_bracket(False)
    return a

tools = u.AssetToolsHelpers.get_asset_tools()
path, name = tools.create_unique_asset_name('/Game/Eyes/AS_Zack_EyeStudy', '_Edit')
clip = create_seq(name, motion['FRAMES'], motion['RATE'], motion['curves']())
if not u.EditorAssetLibrary.save_loaded_asset(clip,False):
    raise RuntimeError("Could not save " + name)
u.EditorAssetLibrary.sync_browser_to_objects([clip.get_path_name()])
u.log("Selected " + clip.get_path_name() + ". Run Preview.py to see the edit.")
