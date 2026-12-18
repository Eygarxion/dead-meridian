import json
import math
import os
import sys

import bpy
import numpy as np

OUT = os.environ.get('MENU_OUT', '/home/claude/menu/out')


def conv(p):
    return (p[0], -p[2], p[1])


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.render.threads_mode = 'AUTO'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.render.film_transparent = False
    return scene


def atlas_material(name, image_path, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(image_path)
    tex.interpolation = 'Closest'
    tex.extension = 'EXTEND'
    col = nt.nodes.new('ShaderNodeVertexColor')
    col.layer_name = 'tint'
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    nt.links.new(tex.outputs['Color'], mix.inputs[1])
    nt.links.new(col.outputs['Color'], mix.inputs[2])
    nt.links.new(mix.outputs[0], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = 0.92
    for key in ('Specular IOR Level', 'Specular'):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = 0.12
    if emission:
        glow = nt.nodes.new('ShaderNodeTexImage')
        glow.image = bpy.data.images.load(emission[0])
        glow.interpolation = 'Closest'
        nt.links.new(glow.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emission[1]
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def quad_mesh(name, verts, uv, colors, mat):
    n = len(verts)
    mesh = bpy.data.meshes.new(name)
    co = np.empty((n * 4, 3), dtype=np.float32)
    v = verts.reshape(-1, 3)
    co[:, 0] = v[:, 0]
    co[:, 1] = -v[:, 2]
    co[:, 2] = v[:, 1]
    mesh.vertices.add(n * 4)
    mesh.vertices.foreach_set('co', co.ravel())
    mesh.loops.add(n * 4)
    mesh.loops.foreach_set('vertex_index', np.arange(n * 4, dtype=np.int32))
    mesh.polygons.add(n)
    mesh.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32))
    mesh.polygons.foreach_set('loop_total', np.full(n, 4, dtype=np.int32))
    layer = mesh.uv_layers.new(name='uv')
    layer.data.foreach_set('uv', uv.reshape(-1).astype(np.float32))
    attr = mesh.color_attributes.new(name='tint', type='FLOAT_COLOR', domain='CORNER')
    rgba = np.ones((n * 4, 4), dtype=np.float32)
    if colors is not None:
        rgba[:, :3] = np.repeat(colors, 4, axis=0)
    attr.data.foreach_set('color', rgba.ravel())
    mesh.materials.append(mat)
    mesh.update()
    mesh.validate()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def city():
    data = np.load(os.path.join(OUT, 'city.npz'))
    mat = atlas_material('city', os.path.join(OUT, 'atlas.png'))
    return quad_mesh('city', data['verts'], data['uv'], data['colors'], mat)


def camera(scene, pos, target, lens=32.0, shift=(0.0, 0.0)):
    cam = bpy.data.cameras.new('cam')
    cam.lens = lens
    cam.sensor_width = 36.0
    cam.shift_x, cam.shift_y = shift
    cam.clip_start = 0.05
    cam.clip_end = 2000
    obj = bpy.data.objects.new('cam', cam)
    scene.collection.objects.link(obj)
    obj.location = conv(pos)
    d = np.array(conv(target)) - np.array(conv(pos))
    from mathutils import Vector
    obj.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = obj
    return obj


def sun(scene, direction, color, strength, angle=2.0):
    light = bpy.data.lights.new('sun', 'SUN')
    light.color = color
    light.energy = strength
    light.angle = math.radians(angle)
    obj = bpy.data.objects.new('sun', light)
    scene.collection.objects.link(obj)
    from mathutils import Vector
    d = Vector(conv(direction))
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return obj


def point(scene, pos, color, power, radius=0.25, name='lamp'):
    light = bpy.data.lights.new(name, 'POINT')
    light.color = color
    light.energy = power
    light.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = conv(pos)
    return obj


def sky(scene, color, strength):
    world = bpy.data.worlds.new('world')
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*color, 1.0)
    bg.inputs[1].default_value = strength
    scene.world = world


def settings(scene, width, height, samples):
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '32'


def render(scene, path, border=None, crop=False):
    scene.render.filepath = path
    if border:
        scene.render.use_border = True
        scene.render.use_crop_to_border = crop
        scene.render.border_min_x, scene.render.border_min_y, scene.render.border_max_x, scene.render.border_max_y = border
    else:
        scene.render.use_border = False
    bpy.ops.render.render(write_still=True)


def depth_material(source):
    name = source.name + '_depth'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    cam = nt.nodes.new('ShaderNodeCameraData')
    emit = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(cam.outputs['View Distance'], emit.inputs['Color'])
    image = None
    for node in source.node_tree.nodes:
        if node.type == 'TEX_IMAGE':
            image = node.image
            break
    if image:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.interpolation = 'Closest'
        clear = nt.nodes.new('ShaderNodeBsdfTransparent')
        mix = nt.nodes.new('ShaderNodeMixShader')
        step = nt.nodes.new('ShaderNodeMath')
        step.operation = 'GREATER_THAN'
        step.inputs[1].default_value = 0.5
        nt.links.new(tex.outputs['Alpha'], step.inputs[0])
        nt.links.new(step.outputs[0], mix.inputs[0])
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(emit.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
    else:
        nt.links.new(emit.outputs[0], out.inputs[0])
    return mat


def render_depth(scene, path, border=None):
    saved = []
    for obj in scene.objects:
        if obj.type == 'MESH':
            for i, slot in enumerate(obj.material_slots):
                saved.append((slot, slot.material))
                slot.material = depth_material(slot.material)
    keep = (scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.filter_width, scene.cycles.use_adaptive_sampling, scene.world)
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.cycles.filter_width = 0.01
    scene.cycles.use_adaptive_sampling = False
    far = bpy.data.worlds.new('far')
    far.use_nodes = True
    far.node_tree.nodes['Background'].inputs[0].default_value = (4000, 4000, 4000, 1)
    scene.world = far
    hidden = [o for o in scene.objects if o.type == 'LIGHT']
    render(scene, path, border)
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.filter_width, scene.cycles.use_adaptive_sampling, scene.world = keep
    for slot, mat in saved:
        slot.material = mat
