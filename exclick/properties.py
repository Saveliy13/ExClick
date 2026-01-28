import bpy

class ExportPrepSettings(bpy.types.PropertyGroup):
    """
    Stores all the settings for the ExClick addon.
    This group is registered to the Scene type, so it can be accessed
    via `context.scene.export_prep_settings`.
    """
    export_prefix: bpy.props.StringProperty(
        name="Export Prefix",
        description="Prefix to be added to object names upon preparation, e.g., 'SM_'",
        default="SM_"
    )
    fix_orientation: bpy.props.BoolProperty(
        name="Fix Orientation",
        description="Rotate the object to align with game engine standards (Y-Up, -Z Forward)",
        default=True
    )
    custom_rotation: bpy.props.FloatVectorProperty(
        name="Rotation (XYZ)",
        description="Custom rotation to apply in degrees",
        default=(0.0, 0.0, 0.0),
        size=3
    )
    pivot_to_bottom: bpy.props.BoolProperty(
        name="Pivot to Bottom",
        description="Move the object's origin to the bottom center of its bounding box",
        default=True
    )
    move_to_origin: bpy.props.BoolProperty(
        name="Move to Origin",
        description="Move the object to the world origin (0,0,0)",
        default=True
    )
    export_mode: bpy.props.EnumProperty(
        name="Export Mode",
        description="Choose how to export selected objects",
        items=[
            ('BATCH', "Batch (Separate Files)", "Export each selected object to its own FBX file"),
            ('SINGLE', "Single File", "Export all selected objects to one FBX file"),
        ],
        default='BATCH'
    )
    use_collection_folder: bpy.props.BoolProperty(
        name="Use Collection Folder",
        description="Create a subfolder with the collection name",
        default=False
    )
    spike_length_percent: bpy.props.FloatProperty(
        name="Spike Length",
        description="Length of visualization spikes as a percentage of object's average dimension",
        subtype='PERCENTAGE',
        default=20.0,
        min=1.0,
        max=100.0
    )
    export_path: bpy.props.StringProperty(
        name="Export Path",
        description="Folder to export FBX files to",
        default="//",
        subtype='DIR_PATH'
    )