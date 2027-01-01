"""Preview a selected eye take in the unsaved startup level of MetaHumanEyes."""
from pathlib import Path
import sys
import time
import traceback
import unreal as u

V, R = u.Vector, u.Rotator
mh = u.get_editor_subsystem(u.MetaHumanCharacterEditorSubsystem)
ed = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
world = editor.get_editor_world()
default_clip = '/Game/Eyes/AS_Zack_EyeStudy'
if Path(u.Paths.get_project_file_path()).stem != 'MetaHumanEyes' or not world.get_path_name().startswith('/Temp/Untitled'):
    raise RuntimeError('Use the untitled startup level of the supplied MetaHumanEyes project.')
clip = next((a for a in u.EditorUtilityLibrary.get_selected_assets()
             if isinstance(a, u.AnimSequence) and a.get_path_name().startswith(default_clip)),
            u.load_asset(default_clip))
if not clip:
    raise RuntimeError('Missing eye take. Check that MetaHuman Creator Core Data is installed.')

# MetaHuman Creator 5.8.1 Orlando. Deltas are in Unreal centimetres.
# Decrease tip projection, raise the tip slightly and bring the outer edges in.
SCULPT = [(62, .015,-.39,.17), (96,-.045,-.20,.105),(97,.045,-.20,.105),
          (109,-.09,-.13,.09),(110,.09,-.13,.09),(63,0,-.08,.14),
          (43,-.185,-.055,.05),(65,.185,-.055,.05),(5,0,-.065,0),
          (111,-.065,-.04,.025),(112,.065,-.04,.025)]
def shape_zack(editor, preset):
    points=editor.get_face_landmarks(preset)
    if len(points)!=125 or abs(points[62].y-13.9453)>.06:
        raise RuntimeError("Expected the original UE 5.8.1 Orlando landmark layout.")
    editor.translate_face_landmarks(preset,[a[0] for a in SCULPT],[u.Vector(*a[1:]) for a in SCULPT])



def hair_tone(hair):
    for index in range(hair.get_num_materials()):
        material=hair.create_dynamic_material_instance(index)
        if material:
            for param,val in [('WhiteAmount',0.),('hairMelanin',.73),('Highlights',0.),('HighlightsIntensity',0.),('OmbreMelanin',.68),('RegionMelanin',.73),('MelaninVariationRough',.22),('HairRoughness',.47)]:
                material.set_scalar_parameter_value(param,val)



class Preview:
    def __init__(self):
        self.character = u.load_asset('/MetaHumanCharacter/Optional/Presets/Orlando')
        self.registered = False
        self.handle = None
        self.busy = False
        self.temporary = []
        self.suspended = []
        self.sequence = self.play()
        self.viewport = ed.get_active_viewport_config_key()
        self.rate = 1.0

    def start(self):
        self.handle = u.register_slate_post_tick_callback(self.tick)

    def stop(self):
        if self.handle is not None:
            u.unregister_slate_post_tick_callback(self.handle)
            self.handle = None
        if world == editor.get_editor_world():
            for actor in self.temporary:
                if u.SystemLibrary.is_valid(actor):
                    actors.destroy_actor(actor)
            for obj, visibility in self.suspended:
                if u.SystemLibrary.is_valid(obj):
                    obj.set_visibility(visibility)
        if self.registered and mh.is_object_added_for_editing(self.character):
            mh.remove_object_to_edit(self.character)
        self.registered = False
        self.temporary.clear()
        self.suspended.clear()

    def tick(self, dt):
        if self.busy:
            return
        self.busy = True
        try:
            if world != editor.get_editor_world():
                self.stop()
                return
            next(self.sequence)
        except StopIteration:
            self.stop()
        except Exception:
            u.log_error(traceback.format_exc())
            self.stop()
        finally:
            self.busy = False

    def play(self):
        if not self.character:
            raise RuntimeError('Orlando is missing from MetaHuman Creator Core Data.')
        self.registered = mh.try_add_object_to_edit(self.character)
        if not self.registered:
            raise RuntimeError('Could not start the Zack preview. Close Orlando in Creator first.')
        yield
        shape_zack(mh, self.character)
        for _ in range(4):
            yield
        actor = mh.spawn_meta_human_actor(self.character, True)
        if not actor:
            raise RuntimeError("The MetaHuman preview actor was unavailable.")
        actor.set_actor_location(V(0,0,0), False, False)
        yield
        mh.assemble_for_preview(self.character)
        for _ in range(40):
            yield
        face = next(c for c in actor.get_components_by_class(u.SkeletalMeshComponent)
                    if c.get_name() == 'Face')
        for groom in actor.get_components_by_class(u.GroomComponent):
            if groom.get_name().lower() == 'hair':
                try:
                    groom.set_editor_property("use_cards",True)
                except Exception:
                    pass
                hair_tone(groom)
            if groom.get_name() == 'Peachfuzz':
                groom.set_visibility(False)
        eyes = (face.get_socket_location('FACIAL_L_Eye') +
                face.get_socket_location('FACIAL_R_Eye')) * 0.5
        for a in actors.get_all_level_actors():
            if isinstance(a, (u.DirectionalLight, u.SkyLight)):
                lamp = a.get_component_by_class(u.LightComponentBase)
                self.suspended.append((lamp, lamp.is_visible()))
                lamp.set_visibility(False)
        for d, power, width, height, spec, color in (
            (V(47,53,27), 4.85, 27,34,0.38,(1.,.93,.86)),
            (V(-38,53,-6), 1.34,80,74,.025,(.645,.82,1))
        ):
            lamp = actors.spawn_actor_from_class(u.RectLight, eyes+d,
                u.MathLibrary.find_look_at_rotation(eyes+d,eyes), True)
            self.temporary.append(lamp)
            l = lamp.get_component_by_class(u.RectLightComponent)
            l.set_mobility(u.ComponentMobility.MOVABLE)
            l.set_light_color(u.LinearColor(*color,1))
            l.set_intensity(power)
            l.set_source_width(width)
            l.set_source_height(height)
            l.set_editor_property('specular_scale',spec)
        for _ in range(100):
            yield
        face.set_forced_lod(1)
        face.set_override_post_process_anim_bp(
            u.load_asset('/MetaHumanCharacter/Face/ABP_Face_PostProcess').generated_class(), True)
        face.play_animation(clip,False)
        face.set_play_rate(0)
        actors.select_nothing()
        ed.set_level_viewport_camera_info(eyes+V(0,85,1.1), R(pitch=-.54,yaw=-90), self.viewport)
        ed.set_level_viewport_fov(9.15, self.viewport)
        ed.editor_set_viewport_realtime(True, self.viewport)
        u.SystemLibrary.execute_console_command(world, 'r.EyeAdaptationQuality 0')
        u.SystemLibrary.execute_console_command(world, 'r.MotionBlurQuality 0')
        u.log('Previewing ' + clip.get_name())
        start = time.monotonic()
        while u.SystemLibrary.is_valid(face):
            t = ((time.monotonic()-start) * self.rate) % clip.get_play_length()
            face.set_position(t, False)
            face.override_animation_data(clip, False, False, t, 1.)
            yield

if hasattr(sys, '_zack_eye_study'):
    sys._zack_eye_study.stop()
sys._zack_eye_study = Preview()
sys._zack_eye_study.start()
