#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#
# Extracts the system_ext/product blobs in proprietary-files.txt (Pixel
# telephony: MediaTek RIL glue, IMS, carrier settings, eSIM) into
# vendor/google/yogi. The stock vendor/kernel images are handled separately
# by extract-images.sh (vendor/google/yogi-images).
#
#   ./extract-files.py <dumpyara dump of the stock factory image>
#

from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove_proto_version_suffix,
    lib_fixups_user_type,
    libs_proto_6_33_5,
)

# Stock's libraries link libprotobuf-cpp-lite-6.33.5.so, which our build makes from
# the libprotobuf-cpp-lite module.
lib_fixups: lib_fixups_user_type = {
    libs_proto_6_33_5: lib_fixup_remove_proto_version_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'product/etc/felica/common.cfg': blob_fixup()
        .patch_file('osaifu-keitai.patch'),
    'system_ext/priv-app/PixelDisplayService/PixelDisplayService.apk': blob_fixup()
        .apktool_patch('pixeldisplayservice-patches'),
}  # fmt: skip

namespace_imports = [
    'hardware/google/interfaces',
    'hardware/google/pixel',
]

module = ExtractUtilsModule(
    'yogi',
    'google',
    blob_fixups=blob_fixups,
    namespace_imports=namespace_imports,
    lib_fixups=lib_fixups,
    add_generated_carriersettings_file=True,
)

gms_module = ExtractUtilsModule(
    'yogi-gms',
    'google',
    device_rel_path='device/google/yogi',
    namespace_imports=namespace_imports,
    lib_fixups=lib_fixups,
    skip_main_proprietary_file=True,
)
gms_module.add_proprietary_file('proprietary-files-gms.txt')

if __name__ == '__main__':
    utils = ExtractUtils(module, [gms_module])
    utils.run()
