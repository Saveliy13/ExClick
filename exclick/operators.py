import bpy
import math
import os
from . import utils

class EXP_OT_apply_prep(bpy.types.Operator):
    """Applies transforms, fixes orientation, sets pivot, and renames object"""
    bl_idname = "exp.apply_prep"
    bl_label = "Prepare for Export"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        settings = context.scene.export_prep_settings
        
        # Create a snapshot of selected mesh objects
        objs = [o for o in context.selected_objects if o.type == 'MESH']
        
        if not objs:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}

        # Deselect all to process objects individually safely
        bpy.ops.object.select_all(action='DESELECT')

        count = 0
        for obj in objs:
            # Select and make active
            obj.select_set(True)
            context.view_layer.objects.active = obj
            
            # 1. Apply Transforms (Location is usually kept, but Rotation/Scale are applied)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

            # 2. Fix Orientation (Optional)
            if settings.fix_orientation:
                # Apply custom rotation defined in settings (Absolute assignment)
                # This behaves like entering values in the Transform panel
                obj.rotation_mode = 'XYZ'
                obj.rotation_euler = (
                    math.radians(settings.custom_rotation[0]),
                    math.radians(settings.custom_rotation[1]),
                    math.radians(settings.custom_rotation[2])
                )

                bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

            # 3. Pivot to Bottom (Optional)
            if settings.pivot_to_bottom:
                # We call the logic directly via the operator to reuse code
                bpy.ops.exp.set_pivot()

            # Move to World Origin
            if settings.move_to_origin:
                obj.location = (0.0, 0.0, 0.0)

            # 4. Rename
            if settings.export_prefix and not obj.name.startswith(settings.export_prefix):
                obj.name = settings.export_prefix + obj.name

            # Deselect before next iteration
            obj.select_set(False)
            count += 1

        # Restore original selection
        for obj in objs:
            obj.select_set(True)
        if objs:
            context.view_layer.objects.active = objs[0]

        self.report({'INFO'}, f"Prepared {count} objects.")
        return {'FINISHED'}


class EXP_OT_reset_rotation(bpy.types.Operator):
    """Resets custom rotation to default (0, 0, 0)"""
    bl_idname = "exp.reset_rotation"
    bl_label = "Reset Rotation"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        context.scene.export_prep_settings.custom_rotation = (0.0, 0.0, 0.0)
        return {'FINISHED'}


class EXP_OT_set_pivot(bpy.types.Operator):
    """Sets the object origin to the bottom center of its bounding box"""
    bl_idname = "exp.set_pivot"
    bl_label = "Set Pivot to Bottom"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # Save current cursor location to restore later
        cursor_loc = context.scene.cursor.location.copy()
        
        objs = [o for o in context.selected_objects if o.type == 'MESH']
        if not objs:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}

        # We must process individually because origin_set(type='ORIGIN_CURSOR') 
        # sets all selected objects to the *same* cursor location.
        bpy.ops.object.select_all(action='DESELECT')
        
        for obj in objs:
            obj.select_set(True)
            context.view_layer.objects.active = obj
            
            center_bottom = utils.get_bounds_center_bottom(obj)
            if center_bottom:
                context.scene.cursor.location = center_bottom
                bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
            
            obj.select_set(False)

        # Restore selection and cursor
        for obj in objs:
            obj.select_set(True)
        context.scene.cursor.location = cursor_loc
        
        return {'FINISHED'}


class EXP_OT_check_mesh(bpy.types.Operator):
    """Validates mesh for N-gons and missing UVs"""
    bl_idname = "exp.check_mesh"
    bl_label = "Validate Mesh"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        objs = [o for o in context.selected_objects if o.type == 'MESH']
        if not objs:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}

        # Ensure we are in Object Mode to modify selection data safely
        if context.active_object and context.active_object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        settings = context.scene.export_prep_settings
        issues_found = False
        for obj in objs:
            issues = utils.validate_topology(obj, settings.spike_length_percent)
            if issues:
                issues_found = True
                self.report({'WARNING'}, f"[{obj.name}]: {', '.join(issues)}")

        if not issues_found:
            self.report({'INFO'}, "No mesh issues found.")
        else:
            # Switch to Edit Mode so the user can see the selected problematic faces
            if context.view_layer.objects.active:
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_mode(type="FACE")

        return {'FINISHED'}


class EXP_OT_cleanup_visualization(bpy.types.Operator):
    """Removes visualization spikes (loose geometry) created by Validate Mesh"""
    bl_idname = "exp.cleanup_visualization"
    bl_label = "Clean Up Visualization"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # Ensure we are in Object Mode to modify mesh data safely
        if context.active_object and context.active_object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        objs = [o for o in context.selected_objects if o.type == 'MESH']
        if not objs:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}

        for obj in objs:
            utils.cleanup_visualization(obj)
            
        self.report({'INFO'}, "Visualization cleaned up.")
        return {'FINISHED'}


class EXP_OT_export_fbx(bpy.types.Operator):
    """Export selected objects to FBX in the specified directory"""
    bl_idname = "exp.export_fbx"
    bl_label = "Export FBX"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        settings = context.scene.export_prep_settings
        
        # Create a snapshot of selected objects
        selected_objects = context.selected_objects[:]
        
        if not selected_objects:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        # Resolve path (handles // for relative paths)
        target_dir = bpy.path.abspath(settings.export_path)
        if not os.path.exists(target_dir):
            try:
                os.makedirs(target_dir)
            except OSError:
                self.report({'ERROR'}, f"Cannot create directory: {target_dir}")
                return {'CANCELLED'}

        if settings.export_mode == 'SINGLE':
            # Single file export logic
            obj = context.view_layer.objects.active
            if not obj or obj not in selected_objects:
                obj = selected_objects[0]
            
            export_dir = target_dir
            if settings.use_collection_folder and obj.users_collection:
                col_name = obj.users_collection[0].name
                export_dir = os.path.join(target_dir, col_name)
                os.makedirs(export_dir, exist_ok=True)
            
            filename = f"{obj.name}.fbx"
            filepath = os.path.join(export_dir, filename)
            
            bpy.ops.export_scene.fbx(
                filepath=filepath,
                use_selection=True,
                axis_forward='-Z',
                axis_up='Y',
                apply_scale_options='FBX_SCALE_ALL'
            )
            self.report({'INFO'}, f"Exported 1 file: {filename}")

        else:
            # Batch export logic
            # Deselect all to process individually
            bpy.ops.object.select_all(action='DESELECT')

            count = 0
            for obj in selected_objects:
                obj.select_set(True)
                context.view_layer.objects.active = obj

                export_dir = target_dir
                if settings.use_collection_folder and obj.users_collection:
                    col_name = obj.users_collection[0].name
                    export_dir = os.path.join(target_dir, col_name)
                    os.makedirs(export_dir, exist_ok=True)

                filename = f"{obj.name}.fbx"
                filepath = os.path.join(export_dir, filename)

                # Export FBX with standard Game Engine settings
                bpy.ops.export_scene.fbx(
                    filepath=filepath,
                    use_selection=True,
                    axis_forward='-Z',
                    axis_up='Y',
                    apply_scale_options='FBX_SCALE_ALL'
                )
                
                obj.select_set(False)
                count += 1
            
            # Restore selection
            for obj in selected_objects:
                obj.select_set(True)
            if selected_objects:
                context.view_layer.objects.active = selected_objects[0]
            
            self.report({'INFO'}, f"Exported {count} files.")
            
        return {'FINISHED'}