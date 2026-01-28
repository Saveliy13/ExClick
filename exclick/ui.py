import bpy

class EXP_PT_main_panel(bpy.types.Panel):
    """Creates a Panel in the Sidebar of the 3D Viewport"""
    bl_label = "ExClick"
    bl_idname = "EXP_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'ExClick' # This will be the tab name in the N-Panel

    def draw(self, context):
        """Defines the layout of the panel"""
        layout = self.layout
        layout.use_property_split = True # Splits the label and input field (alignment like in Blender properties)
        layout.use_property_decorate = False # Removes the animation dot on the right (optional)

        scene = context.scene
        settings = scene.export_prep_settings

        # --- Settings Section ---
        box = layout.box()
        box.label(text="Settings", icon='SETTINGS')
        box.prop(settings, "export_prefix")
        box.prop(settings, "fix_orientation")
        
        if settings.fix_orientation:
            col = box.column(align=True)
            col.use_property_split = False
            col.prop(settings, "custom_rotation", index=0, text="X")
            col.prop(settings, "custom_rotation", index=1, text="Y")
            col.prop(settings, "custom_rotation", index=2, text="Z")
            col.operator("exp.reset_rotation", text="Reset", icon='LOOP_BACK')
            
        box.prop(settings, "pivot_to_bottom")
        box.prop(settings, "move_to_origin")
        box.prop(settings, "export_mode")
        box.prop(settings, "use_collection_folder")
        box.prop(settings, "export_path")

        layout.separator()

        # --- Operators Section ---
        box = layout.box()
        box.label(text="Actions", icon='PLAY')
        
        # Main operator button
        row = box.row()
        row.scale_y = 1.5 # Make the main button bigger
        row.operator("exp.apply_prep", text="Prepare for Export", icon='EXPORT')
        
        row = box.row()
        row.scale_y = 1.2
        row.operator("exp.export_fbx", text="Export FBX", icon='FILE_TICK')

        # Individual utility operators
        box.operator("exp.set_pivot", text="Set Pivot to Bottom", icon='EMPTY_ARROWS')
        box.prop(settings, "spike_length_percent")
        box.operator("exp.check_mesh", text="Validate Mesh", icon='MESH_DATA')
        box.operator("exp.cleanup_visualization", text="Clean Up Visualization", icon='BRUSH_DATA')