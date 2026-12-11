#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)

from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)

from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/motorola/vienna',
    'hardware/google/interfaces',
    'hardware/google/pixel',
    'hardware/mediatek',
    'hardware/mediatek/libmtkperf_client',
    'hardware/motorola',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    # Avoid pulling sensors-V2 alongside sensorservice-V1 (sensors-V3).
    'android.hardware.sensors-V2-ndk': lib_fixup_remove,
}

blob_fixups: blob_fixups_user_type = {
    'vendor/lib64/hw/hwcomposer.mtk_common.so': blob_fixup()
        .add_needed('libprocessgroup_shim.so'),
    'vendor/lib64/hw/mt6878/vendor.mediatek.hardware.pq_aidl-impl.so': blob_fixup()
        .add_needed('libui_shim.so')
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v31.so'),
    (
        'vendor/lib64/mt6878/libmmlpqImpl.so',
        'vendor/lib64/libpqxmlflagparser.so',
        'vendor/lib64/libpqxmlparser.so',
        'vendor/lib64/libsilkybrightnesscore.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v31.so'),
    (
        'vendor/bin/hw/mt6878/android.hardware.graphics.allocator-V2-service-mediatek.mt6878',
        'vendor/lib64/egl/mt6878/libGLES_mali.so',
        'vendor/lib64/hw/mt6878/android.hardware.graphics.allocator-V2-mediatek.so',
        'vendor/lib64/hw/mt6878/android.hardware.graphics.mapper@4.0-impl-mediatek.so',
        'vendor/lib64/hw/mt6878/mapper.mediatek.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V2-ndk.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V4-ndk.so',
        'vendor/lib64/vendor.mediatek.hardware.pq_aidl-V7-ndk.so',
    ): blob_fixup()
        .replace_needed(
            'android.hardware.graphics.common-V4-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so',
        ),
    'vendor/lib64/mt6878/libpqconfig.so': blob_fixup()
        .replace_needed(
            'android.hardware.sensors-V2-ndk.so',
            'android.hardware.sensors-V3-ndk.so',
        ),
    'vendor/lib64/vendor.mediatek.hardware.bluetooth.audio-V1-ndk.so': blob_fixup()
        .replace_needed(
            'android.hardware.audio.common-V1-ndk.so',
            'android.hardware.audio.common-V2-ndk.so',
        ),
    'vendor/lib64/hw/audio.primary.mediatek.so': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v31.so')
        .replace_needed('libalsautils.so', 'libalsautils-v31.so')
        .binary_regex_replace(b'A2dpsuspendonly', b'A2dpSuspended\x00\x00')
        .binary_regex_replace(b'BTAudiosuspend', b'A2dpSuspended\x00'),
    'vendor/lib64/librt_extamp_intf.so': blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v31.so'),
    (
        'vendor/lib64/libnvram.so',
        'vendor/lib64/libsysenv.so',
    ): blob_fixup()
        .add_needed('libbase_shim.so'),
    'vendor/bin/hw/android.hardware.biometrics.fingerprint-service-rbs': blob_fixup()
        .replace_needed(
            'android.hardware.biometrics.common.thread.so',
            'android.hardware.biometrics.common.thread-v3.so',
        )
        .replace_needed(
            'android.hardware.biometrics.common.util.so',
            'android.hardware.biometrics.common.util-v3.so',
        ),
    # libui (A16) links graphics allocator-V2/common-V7; these blobs carry
    # stock's V1/V4 NEEDED entries - retarget like the graphics blobs above
    (
        'vendor/lib64/mt6878/libmtkcam_grallocutils.so',
        'vendor/lib64/libmtkcam_grallocutils_aidlv1helper.so',
    ): blob_fixup()
        .replace_needed(
            'android.hardware.graphics.allocator-V1-ndk.so',
            'android.hardware.graphics.allocator-V2-ndk.so',
        )
        .replace_needed(
            'android.hardware.graphics.common-V4-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so',
        ),
    # isphal AIDL stub imports zero symbols from graphics.common-V4
    # (parcelables are header-only); V4 clashes with libui's V7 in dependents
    'vendor/lib64/vendor.mediatek.hardware.camera.isphal-V1-ndk.so': blob_fixup()
        .remove_needed('android.hardware.graphics.common-V4-ndk.so'),
    # camera.common-V2 is an unfrozen dev version in this tree; the blob uses
    # zero symbols from the stub (AIDL parcelables are header-only)
    'vendor/lib64/mt6878/libmtkcam_hal_aidl_common.so': blob_fixup()
        .remove_needed('android.hardware.camera.common-V2-ndk.so'),
    # blob imports liblog symbols without declaring liblog in DT_NEEDED
    'vendor/lib64/mt6878/lib3a.ae.stat.so': blob_fixup()
        .add_needed('liblog.so'),
    'vendor/bin/hw/mtkfusionrild': blob_fixup()
        .add_needed('libutils-v32.so'),
    # blob imports liblog symbols without declaring liblog_vendor (round-2 blob)
    'vendor/lib64/libarmnn_ndk.mtk.vndk.so': blob_fixup()
        .add_needed('liblog_vendor.so'),
    # codec2_vndk imports GraphicBufferMapper without declaring libui_shim
    'vendor/lib64/libcodec2_vndk.so': blob_fixup()
        .add_needed('libui_shim.so'),
    # FSR codec blob links graphics.common V4; only V7 exists in this tree
    'vendor/lib64/libcodec2_fsr.so': blob_fixup()
        .replace_needed(
            'android.hardware.graphics.common-V4-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so',
        ),
}  # fmt: skip

module = ExtractUtilsModule(
    'vienna',
    'motorola',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
