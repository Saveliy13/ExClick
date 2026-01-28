import bpy
import mathutils
import bmesh

def get_bounds_center_bottom(obj):
    """
    Calculates the center bottom point of the object's geometry in world space.
    Uses actual vertices for accuracy if the object is rotated.
    """
    if not obj or obj.type != 'MESH':
        return None

    mw = obj.matrix_world
    
    # Check if the object has rotation.
    # If rotated, bounding box corners give a loose fit (lower than actual mesh),
    # so we must iterate vertices for accuracy.
    loc, rot, scale = mw.decompose()
    has_rotation = abs(abs(rot.w) - 1.0) > 1e-6

    if not has_rotation:
        # FAST PATH: Use Bounding Box (accurate when aligned to world axes)
        bbox_corners = [mw @ mathutils.Vector(corner) for corner in obj.bound_box]
        
        min_z = min(v.z for v in bbox_corners)
        min_x = min(v.x for v in bbox_corners)
        max_x = max(v.x for v in bbox_corners)
        min_y = min(v.y for v in bbox_corners)
        max_y = max(v.y for v in bbox_corners)

    else:
        # ACCURATE PATH: Iterate vertices (necessary for rotated spheres/cones etc)
        mesh = obj.data
        if not mesh.vertices:
            return mw.translation

        # Initialize with first vertex
        v0 = mw @ mesh.vertices[0].co
        min_x, max_x = v0.x, v0.x
        min_y, max_y = v0.y, v0.y
        min_z = v0.z

        for v in mesh.vertices:
            world_v = mw @ v.co
            if world_v.x < min_x: min_x = world_v.x
            if world_v.x > max_x: max_x = world_v.x
            if world_v.y < min_y: min_y = world_v.y
            if world_v.y > max_y: max_y = world_v.y
            if world_v.z < min_z: min_z = world_v.z

    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    
    return mathutils.Vector((center_x, center_y, min_z))

def validate_topology(obj, spike_length_percent=20.0):
    """
    Checks the mesh for N-gons (faces with > 4 vertices) and missing UV maps.
    Returns a list of strings describing issues found.
    """
    issues = []
    if obj.type != 'MESH':
        return issues

    mesh = obj.data
    
    # Use BMesh to analyze and modify geometry (add visualization spikes)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    
    # Create (or get) a custom layer to tag our spikes so we don't delete user's loose geometry later
    spike_layer = bm.verts.layers.int.get("export_prep_spike")
    if not spike_layer:
        spike_layer = bm.verts.layers.int.new("export_prep_spike")
    
    # Deselect all
    for v in bm.verts: v.select = False
    for e in bm.edges: e.select = False
    for f in bm.faces: f.select = False
    
    # Check for N-gons
    ngons_count = 0
    zero_area_count = 0
    
    # Calculate dynamic spike length based on object size and setting
    if obj.dimensions and max(obj.dimensions) > 0:
        avg_dim = sum(obj.dimensions) / 3.0
        spike_length = avg_dim * (spike_length_percent / 100.0)
    else:
        # Fallback for objects with no dimensions, use a base of 1.0m
        spike_length = 1.0 * (spike_length_percent / 100.0)
    
    # Calculate object center (local space) to direct spikes outwards
    bbox_center = mathutils.Vector((0.0, 0.0, 0.0))
    if obj.bound_box:
        bbox_center = sum((mathutils.Vector(b) for b in obj.bound_box), mathutils.Vector((0.0, 0.0, 0.0))) / 8.0

    # Iterate over a copy of faces because we might add geometry
    for face in list(bm.faces):
        is_ngon = len(face.verts) > 4
        is_zero_area = face.calc_area() < 1e-6

        if is_ngon:
            ngons_count += 1
        
        if is_zero_area:
            zero_area_count += 1

        if is_ngon or is_zero_area:
            face.select = True
            
            # Create a visual spike (loose edge) from the center for any bad face
            center = face.calc_center_median()
            
            # Direction from mesh center to face center (always outwards)
            spike_dir = center - bbox_center
            if spike_dir.length_squared < 1e-6:
                spike_dir = face.normal.copy()
            else:
                spike_dir.normalize()
            
            v1 = bm.verts.new(center)
            v2 = bm.verts.new(center + spike_dir * spike_length)
            v1[spike_layer] = 1
            v2[spike_layer] = 1
            e = bm.edges.new((v1, v2))
            e.select = True
            v1.select = True
            v2.select = True
    
    if ngons_count > 0:
        issues.append(f"Found {ngons_count} N-gons (faces with > 4 vertices)")

    if zero_area_count > 0:
        issues.append(f"Found {zero_area_count} faces with zero area (marked with spikes)")

    # Write back to mesh
    bm.to_mesh(mesh)
    bm.free()

    # Check for UV Maps
    if not mesh.uv_layers:
        issues.append("Object has no UV Maps")

    return issues

def cleanup_visualization(obj):
    """
    Removes loose geometry (vertices not connected to faces), 
    which effectively cleans up the visualization spikes.
    """
    if obj.type != 'MESH':
        return 0

    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)

    # Find verts tagged as spikes using our custom layer
    spike_layer = bm.verts.layers.int.get("export_prep_spike")
    count = 0
    
    if spike_layer:
        verts_to_delete = [v for v in bm.verts if v[spike_layer] == 1]
        count = len(verts_to_delete)
        
        if verts_to_delete:
            bmesh.ops.delete(bm, geom=verts_to_delete, context='VERTS')
        
        # Remove the layer to clean up the mesh data completely
        bm.verts.layers.int.remove(spike_layer)
        bm.to_mesh(mesh)
    
    bm.free()
    return count