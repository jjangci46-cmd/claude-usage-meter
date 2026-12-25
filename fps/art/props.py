"""Poly Haven(CC0) 소품을 모아 삼각형 수를 줄이고 한 파일로 정리한다. python props.py 받은폴더 출력.blend [있던.blend]
있던 파일을 주면 거기 없는 것만 더한다"""
import bpy, sys, os, numpy as np; from mathutils import Matrix, Vector
src, out = sys.argv[1:3]
# 이름: (목표 삼각형, 골라 쓸 조각). 조각이 없으면 전부 합친다
T = dict(Barrel_01=1500, Barrel_02=1500, barrel_03=1473, wooden_crate_01=2600, wooden_crate_02=2600, concrete_road_barrier=3600, metal_toolbox=3500, steel_frame_shelves_01=3400, steel_frame_shelves_02=3400, cardboard_box_01=1500, plastic_crate_02=2200, industrial_wall_lamp=2400, old_tyre=1600, barrel_stove=2600, korean_fire_extinguisher_01=3000, utility_box_01=1800, utility_box_02=1800, power_box_01=2600, security_camera_01=2200, metal_trash_can=2200, old_military_crate=2800, metal_office_desk=3200, worn_metal_rack=3200, caged_hanging_light=3000, propane_tank=1800, metal_jerrycan=2200, hand_truck=3400, covered_car=5200, street_lamp_01=2200, concrete_road_barrier_02=2600, Television_01=1400, GreenChair_01=2000, SchoolChair_01=1800, metal_tool_chest=3000, painted_wooden_bench=630, cement_bag=844, potted_plant_01=5200, exterior_aircon_unit=2600, rollershutter_window_01=1100, water_manhole_cover=700, garden_hose_wall_mounted_01=2400, Drill_01=1500, bench_vice_01=1700, spray_paint_bottles=1600, wall_clock=1300, plastic_container=1500, wooden_ladder=1500, trashbag=1500, security_light=1200, fire_alarm=900)
PICK = dict(exterior_aircon_unit=lambda q: 'rusted' not in q, rollershutter_window_01=lambda q: 'graffiti' not in q, metal_trash_can=lambda q: 'rust' not in q, old_military_crate=lambda q: q.endswith('_a')); SCALE = dict(steel_frame_shelves_01=.1)
bpy.ops.wm.read_factory_settings(use_empty=True) if len(sys.argv) < 4 else bpy.ops.wm.open_mainfile(filepath=sys.argv[3])
for n, t in T.items():
    if n in bpy.data.objects: continue
    if not os.path.exists(f'{src}/{n}/m.gltf'): print('없다', n); continue
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/{n}/m.gltf'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and PICK.get(n, lambda q: True)(o.name)]
    dims = [(o.name, [round(v, 2) for v in o.dimensions]) for o in ms]
    for o in ms: m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world = Matrix()
    for o in new:
        if o not in ms: bpy.data.objects.remove(o, do_unlink=True)
    if len(ms) > 1:
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join()
    o = ms[0]; o.name = o.data.name = n; tri = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tri > t: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = t / tri; q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    o.data.transform(Matrix.Scale(SCALE.get(n, 1), 4)); v = np.array([p.co for p in o.data.vertices]); lo, hi = v.min(0), v.max(0); o.data.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))); print(n, tri, '→', sum(len(p.vertices) - 2 for p in o.data.polygons), '점', len(o.data.vertices), '크기', (hi - lo).round(2).tolist(), '재질', len(o.data.materials), dims if len(dims) > 1 else '', flush=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
