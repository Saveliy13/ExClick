import bpy

# Import addon modules as defined in project_map.md
from . import properties
from . import operators
from . import ui

# A list of all classes to register, in order.
# The order matters if classes depend on each other. For example,
# UI panels often depend on operators and properties.
classes_to_register = (
    properties.ExportPrepSettings,
    operators.EXP_OT_apply_prep,
    operators.EXP_OT_reset_rotation,
    operators.EXP_OT_set_pivot,
    operators.EXP_OT_check_mesh,
    operators.EXP_OT_cleanup_visualization,
    operators.EXP_OT_export_fbx,
    ui.EXP_PT_main_panel,
)

def register():
    """
    Registers all addon classes and adds the property group to the scene.
    This function is called when the addon is enabled.
    """
    for cls in classes_to_register:
        bpy.utils.register_class(cls)

    # Add the PropertyGroup to the Scene type, making it accessible via context.scene
    bpy.types.Scene.export_prep_settings = bpy.props.PointerProperty(type=properties.ExportPrepSettings)

def unregister():
    """
    Unregisters all addon classes and removes the property group.
    This function is called when the addon is disabled.
    """
    del bpy.types.Scene.export_prep_settings

    for cls in reversed(classes_to_register):
        bpy.utils.unregister_class(cls)