import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def limb(a, b, r):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
def ball(p, r, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=p)
def box(p, s):
    bpy.ops.mesh.primitive_cube_add(location=p); bpy.context.object.scale = s
# seated figure facing +X, right side (-Y) toward camera
box((0.02, 0, 0.6), (0.12, 0.15, 0.07))                 # pelvis
limb((0, 0, 0.6), (0.14, 0, 1.02), 0.17)              # torso leaning forward
ball((0.16, 0, 1.0), 0.2)                              # chest/shoulders
limb((0.18, 0, 1.12), (0.22, 0, 1.2), 0.06)            # neck
ball((0.27, 0.0, 1.32), 0.14)                          # head (no face)
# right arm: elbow on table, hand under chin
limb((0.14, -0.2, 1.05), (0.42, -0.14, 0.8), 0.055)
ball((0.42, -0.14, 0.8), 0.06)
limb((0.42, -0.14, 0.8), (0.38, -0.04, 1.17), 0.05)
ball((0.37, -0.03, 1.2), 0.065)                        # fist under chin
# left arm resting on table
limb((0.14, 0.2, 1.05), (0.4, 0.26, 0.82), 0.055)
limb((0.4, 0.26, 0.82), (0.66, 0.1, 0.8), 0.05)
ball((0.68, 0.08, 0.8), 0.06)
# legs
for y in (-0.1, 0.1):
    limb((0.05, y, 0.55), (0.45, y, 0.55), 0.075)
    limb((0.45, y, 0.55), (0.45, y, 0.05), 0.06)
    box((0.5, y, 0.03), (0.1, 0.05, 0.03))
limb((-0.02, 0, 0), (-0.02, 0, 0.52), 0.11)                     # stool
box((0.85, 0, 0.75), (0.5, 0.65, 0.025))               # table top
limb((1.25, -0.55, 0), (1.25, -0.55, 0.73), 0.025); limb((1.25, 0.55, 0), (1.25, 0.55, 0.73), 0.025)
limb((0.45, -0.55, 0), (0.45, -0.55, 0.73), 0.025)
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.location = (-1.9, -2.3, 1.5)
d = Vector((0.35, 0, 0.75)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 52
sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.75, 0.75, 0.78)
sh.show_object_outline = True; sh.object_outline_color = (0, 0, 0); sh.show_cavity = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 820, 760
sc.render.filepath = "/tmp/w/bl/fig.png"
bpy.ops.render.render(write_still=True)
