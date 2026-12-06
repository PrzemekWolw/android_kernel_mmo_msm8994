#!/usr/bin/env python3
"""Host ELF interposition tests; no ADB, vendor binaries, or device access."""
import os
from pathlib import Path
import subprocess
import tempfile


def run(*args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, text=True, **kwargs)


def main():
    source = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="talkman-ril-init-test-") as temp:
        work = Path(temp)
        (work / "include/android").mkdir(parents=True)
        (work / "include/sys").mkdir()
        (work / "include/android/log.h").write_text(
            "#define ANDROID_LOG_INFO 4\n"
            "int __android_log_print(int, const char *, const char *, ...);\n")
        (work / "include/sys/system_properties.h").write_text(
            "#define PROP_VALUE_MAX 92\n"
            "int __system_property_get(const char *, char *);\n")
        (work / "vendor.c").write_text(
            '#include <stdio.h>\n'
            'int qcci_qmi_vs_nv_init(void) { puts("vendor-called"); return 42; }\n')
        (work / "driver.c").write_text(r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
extern int qcci_qmi_vs_nv_init(void);
int __system_property_get(const char *name, char *out)
{
    const char *value = NULL;
    if (!strcmp(name, "ro.boot.hardware"))
        value = getenv("TALKMAN_TEST_HARDWARE");
    if (!value || strlen(value) >= 92) {
        out[0] = 0;
        return 0;
    }
    strcpy(out, value);
    return strlen(out);
}
int __android_log_print(int level, const char *tag, const char *format, ...)
{
    (void)level; (void)tag; (void)format;
    return 0;
}
int main(void) { printf("result=%d\n", qcci_qmi_vs_nv_init()); return 0; }
''')
        common = ("cc", "-Wall", "-Wextra", "-Werror")
        vendor = work / "libvss_nv_core.so"
        shim = work / "libtalkman_ril_init.so"
        driver = work / "driver"
        run(*common, "-shared", "-fPIC", str(work / "vendor.c"), "-o", str(vendor))
        run(*common, "-shared", "-fPIC", "-I", str(work / "include"),
            str(source / "talkman-ril-init.c"),
            "-ldl", "-o", str(shim))
        run(*common, str(work / "driver.c"), "-Wl,--export-dynamic",
            "-L", str(work), "-lvss_nv_core", "-o", str(driver))

        cases = [
            ("Talkman hardware property returns unavailable", "talkman", True, -1),
            ("other hardware forwards vendor init", "other", True, 42),
            ("missing hardware property forwards", None, True, 42),
            ("not preloaded leaves vendor unchanged", "talkman", False, 42),
        ]
        for label, hardware, preload, expected in cases:
            env = os.environ.copy()
            env["LD_LIBRARY_PATH"] = str(work)
            env.pop("LD_PRELOAD", None)
            env.pop("TALKMAN_TEST_HARDWARE", None)
            if hardware is not None:
                env["TALKMAN_TEST_HARDWARE"] = hardware
            if preload:
                env["LD_PRELOAD"] = str(shim)
            output = run(str(driver), env=env).stdout
            assert f"result={expected}\n" in output, (label, output)
            assert ("vendor-called" in output) == (expected == 42), (label, output)
            print(f"PASS: {label}")
        print(f"{len(cases)} host checks passed; Android runtime/PIN timing not tested.")


if __name__ == "__main__":
    main()
