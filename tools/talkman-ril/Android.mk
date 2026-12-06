# SPDX-License-Identifier: GPL-2.0-only
# Include explicitly from a Talkman device tree; the kernel build does not
# install or enable these Android userspace services.
LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := libtalkman_ds_target
LOCAL_SRC_FILES := talkman-ds-target.c
LOCAL_CFLAGS := -Wall -Wextra -Werror
LOCAL_SHARED_LIBRARIES := libdl
LOCAL_VENDOR_MODULE := true
LOCAL_MULTILIB := 64
include $(BUILD_SHARED_LIBRARY)

# Talkman vendor stack: preload only in rild, after verifying the LG timeout.
include $(CLEAR_VARS)
LOCAL_MODULE := libtalkman_ril_init
LOCAL_SRC_FILES := talkman-ril-init.c
LOCAL_CFLAGS := -Wall -Wextra -Werror
LOCAL_SHARED_LIBRARIES := libdl liblog
LOCAL_VENDOR_MODULE := true
LOCAL_MULTILIB := 64
include $(BUILD_SHARED_LIBRARY)

include $(CLEAR_VARS)
LOCAL_MODULE := talkman-uim-bootstrap
LOCAL_SRC_FILES := talkman-uim-bootstrap.c
LOCAL_CFLAGS := -Wall -Wextra -Werror
LOCAL_SHARED_LIBRARIES := libdl liblog
LOCAL_INIT_RC := talkman-uim-bootstrap.rc
LOCAL_VENDOR_MODULE := true
LOCAL_MULTILIB := 64
include $(BUILD_EXECUTABLE)

# Modem "ims" profile: IPv4 from the Windows MPSS, IPv4v6 for Android's IMS APN.
include $(CLEAR_VARS)
LOCAL_MODULE := talkman-ims-profile
LOCAL_SRC_FILES := talkman-ims-profile.c
LOCAL_CFLAGS := -Wall -Wextra -Werror
LOCAL_SHARED_LIBRARIES := libdl liblog
LOCAL_INIT_RC := talkman-ims-profile.rc
LOCAL_VENDOR_MODULE := true
LOCAL_MULTILIB := 64
include $(BUILD_EXECUTABLE)
