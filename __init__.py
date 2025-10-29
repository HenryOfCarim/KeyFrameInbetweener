import bpy

addon_keymaps = []


def shift_keyframes(obj, current_frame, direction, selected_bones):
    action = obj.animation_data.action
    for fcurve in action.fcurves:
        if selected_bones:
            for bone_name in selected_bones:
                if fcurve.data_path.startswith(f'pose.bones["{bone_name}"]'):
                    for keyframe in fcurve.keyframe_points:
                        if keyframe.co.x >= current_frame:
                            keyframe.co.x += direction
                            keyframe.handle_left.x += direction
                            keyframe.handle_right.x += direction
        else:
            for keyframe in fcurve.keyframe_points:
                if keyframe.co.x >= current_frame:
                    keyframe.co.x += direction
                    keyframe.handle_left.x += direction
                    keyframe.handle_right.x += direction


class AddRemoveInbetweens_OP(bpy.types.Operator):
    bl_idname = "kfinbetweener.add_remove_inbetweens"
    bl_label = "Add/Remove Inbetweens"
    operation: bpy.props.EnumProperty(
        name="Operation",
        items=[('ADD', "Add", "Adds inbetweens ", 0),
               ('REMOVE', "Remove", "Remove inbetweens", 1)
               ],
        default='ADD',
    )

    def execute(self, context):
        obj = context.active_object
        selected_bones = []
        direction = 1 if self.operation == 'ADD' else -1
        current_frame = context.scene.frame_current
        if obj is not None:
            if obj.type == 'ARMATURE' and obj.mode == 'POSE':
                selected_bones = [pb.bone.name for pb in bpy.context.selected_pose_bones]
            shift_keyframes(obj, current_frame, direction, selected_bones)
            self.report({'INFO'}, f"{self.operation } inbetweens")
        return {'FINISHED'}


def register():
    bpy.utils.register_class(AddRemoveInbetweens_OP)
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name='Window', space_type='EMPTY')
        kmi = km.keymap_items.new("kfinbetweener.add_remove_inbetweens", type='F', value='PRESS', ctrl=True, shift=True)
        kmi.properties.operation = 'ADD'
        kmr = km.keymap_items.new("kfinbetweener.add_remove_inbetweens", type='F', value='PRESS', alt=True, shift=True)
        kmr.properties.operation = 'REMOVE'
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    bpy.utils.unregister_class(AddRemoveInbetweens_OP)
