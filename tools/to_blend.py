"""Editable Blender files from the exported models: python tools/to_blend.py"""
import bpy,os
os.makedirs('blender',exist_ok=True)
for n in('nalu','kimo','theo','mika'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'public/models/{n}.glb');bpy.ops.file.pack_all()
    print(n,len(bpy.data.objects),'objects',len(bpy.data.actions),'actions',len([o for o in bpy.data.objects if o.type=='ARMATURE'][0].data.bones),'bones');bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'blender/{n}.blend'),compress=True)
