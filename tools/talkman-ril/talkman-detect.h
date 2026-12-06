/* SPDX-License-Identifier: GPL-2.0-only */
/*
 * Shared Talkman check for the RIL helpers.
 *
 * Works for the radio UID: /proc/cmdline and the device tree are not
 * readable there, but boot properties are. A Talkman ROM sets
 * androidboot.hardware=talkman.
 */
#ifndef TALKMAN_DETECT_H
#define TALKMAN_DETECT_H

#include <string.h>
#include <sys/system_properties.h>

static inline int talkman_property_is(const char *key, const char *want)
{
	char value[PROP_VALUE_MAX] = { 0 };

	if (__system_property_get(key, value) <= 0)
		return 0;
	return strcmp(value, want) == 0;
}

static inline int is_talkman(void)
{
	return talkman_property_is("ro.boot.hardware", "talkman");
}

#endif /* TALKMAN_DETECT_H */
