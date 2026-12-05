#!/usr/bin/env python3
"""Apply the documented ReSukiSU manual hooks to this Linux 4.14 Sweet tree."""
from pathlib import Path

def replace_exact(path, old, new, expected=1):
    p = Path(path)
    data = p.read_text()
    count = data.count(old)
    if count != expected:
        raise SystemExit(
            f"{path}: expected {expected} matching context(s), found {count}; "
            "refusing to make a partial or guessed patch"
        )
    p.write_text(data.replace(old, new))

# fs/exec.c: this tree is 4.14 (3.14+ API). Hook all native and compat
# execve/execveat entry points while their argument structures are available.
replace_exact(
    "fs/exec.c",
    "/*\n * sys_execve() executes a new program.\n */\nstatic int do_execveat_common(",
    "/*\n * sys_execve() executes a new program.\n */\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "__attribute__((hot))\n"
    "extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr,\n"
    "\t\t\t\tvoid *argv, void *envp, int *flags);\n"
    "#endif\n\n"
    "static int do_execveat_common("
)
replace_exact(
    "fs/exec.c",
    "int do_execve(struct filename *filename,\n"
    "\tconst char __user *const __user *__argv,\n"
    "\tconst char __user *const __user *__envp)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = { .ptr.native = __argv };\n"
    "\tstruct user_arg_ptr envp = { .ptr.native = __envp };\n"
    "\treturn do_execveat_common(AT_FDCWD, filename, argv, envp, 0);\n"
    "}",
    "int do_execve(struct filename *filename,\n"
    "\tconst char __user *const __user *__argv,\n"
    "\tconst char __user *const __user *__envp)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = { .ptr.native = __argv };\n"
    "\tstruct user_arg_ptr envp = { .ptr.native = __envp };\n"
    "\tint ksu_fd = AT_FDCWD;\n"
    "\tint ksu_flags = 0;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_execveat(&ksu_fd, &filename, &argv, &envp, &ksu_flags);\n"
    "#endif\n"
    "\treturn do_execveat_common(ksu_fd, filename, argv, envp, ksu_flags);\n"
    "}"
)
replace_exact(
    "fs/exec.c",
    "int do_execveat(int fd, struct filename *filename,\n"
    "\t\tconst char __user *const __user *__argv,\n"
    "\t\tconst char __user *const __user *__envp,\n"
    "\t\tint flags)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = { .ptr.native = __argv };\n"
    "\tstruct user_arg_ptr envp = { .ptr.native = __envp };\n\n"
    "\treturn do_execveat_common(fd, filename, argv, envp, flags);\n"
    "}",
    "int do_execveat(int fd, struct filename *filename,\n"
    "\t\tconst char __user *const __user *__argv,\n"
    "\t\tconst char __user *const __user *__envp,\n"
    "\t\tint flags)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = { .ptr.native = __argv };\n"
    "\tstruct user_arg_ptr envp = { .ptr.native = __envp };\n"
    "\tint ksu_fd = fd;\n"
    "\tint ksu_flags = flags;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_execveat(&ksu_fd, &filename, &argv, &envp, &ksu_flags);\n"
    "#endif\n"
    "\treturn do_execveat_common(ksu_fd, filename, argv, envp, ksu_flags);\n"
    "}"
)
replace_exact(
    "fs/exec.c",
    "static int compat_do_execve(struct filename *filename,\n"
    "\tconst compat_uptr_t __user *__argv,\n"
    "\tconst compat_uptr_t __user *__envp)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __argv,\n"
    "\t};\n"
    "\tstruct user_arg_ptr envp = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __envp,\n"
    "\t};\n"
    "\treturn do_execveat_common(AT_FDCWD, filename, argv, envp, 0);\n"
    "}",
    "static int compat_do_execve(struct filename *filename,\n"
    "\tconst compat_uptr_t __user *__argv,\n"
    "\tconst compat_uptr_t __user *__envp)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __argv,\n"
    "\t};\n"
    "\tstruct user_arg_ptr envp = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __envp,\n"
    "\t};\n"
    "\tint ksu_fd = AT_FDCWD;\n"
    "\tint ksu_flags = 0;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_execveat(&ksu_fd, &filename, &argv, &envp, &ksu_flags);\n"
    "#endif\n"
    "\treturn do_execveat_common(ksu_fd, filename, argv, envp, ksu_flags);\n"
    "}"
)
replace_exact(
    "fs/exec.c",
    "static int compat_do_execveat(int fd, struct filename *filename,\n"
    "\t\t\t      const compat_uptr_t __user *__argv,\n"
    "\t\t\t      const compat_uptr_t __user *__envp,\n"
    "\t\t\t      int flags)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __argv,\n"
    "\t};\n"
    "\tstruct user_arg_ptr envp = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __envp,\n"
    "\t};\n"
    "\treturn do_execveat_common(fd, filename, argv, envp, flags);\n"
    "}",
    "static int compat_do_execveat(int fd, struct filename *filename,\n"
    "\t\t\t      const compat_uptr_t __user *__argv,\n"
    "\t\t\t      const compat_uptr_t __user *__envp,\n"
    "\t\t\t      int flags)\n"
    "{\n"
    "\tstruct user_arg_ptr argv = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __argv,\n"
    "\t};\n"
    "\tstruct user_arg_ptr envp = {\n"
    "\t\t.is_compat = true,\n"
    "\t\t.ptr.compat = __envp,\n"
    "\t};\n"
    "\tint ksu_fd = fd;\n"
    "\tint ksu_flags = flags;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_execveat(&ksu_fd, &filename, &argv, &envp, &ksu_flags);\n"
    "#endif\n"
    "\treturn do_execveat_common(ksu_fd, filename, argv, envp, ksu_flags);\n"
    "}"
)

# fs/stat.c: pathname and descriptor stat hooks, including 32-bit compat ABI.
replace_exact(
    "fs/stat.c",
    "#if !defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_SYS_NEWFSTATAT)\n"
    "SYSCALL_DEFINE4(newfstatat,",
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "__attribute__((hot))\n"
    "extern int ksu_handle_stat(int *dfd, const char __user **filename_user,\n"
    "\t\t\t\tint *flags);\n"
    "extern void ksu_handle_newfstat_ret(unsigned int *fd,\n"
    "\t\t\t\t\t    struct stat __user **statbuf_ptr);\n"
    "#if defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_COMPAT_STAT64)\n"
    "extern void ksu_handle_fstat64_ret(unsigned long *fd,\n"
    "\t\t\t\t\t    struct stat64 __user **statbuf_ptr);\n"
    "#endif\n"
    "#endif\n\n"
    "#if !defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_SYS_NEWFSTATAT)\n"
    "SYSCALL_DEFINE4(newfstatat,"
)
replace_exact(
    "fs/stat.c",
    "\terror = vfs_fstatat(dfd, filename, &stat, flag);",
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_stat(&dfd, &filename, &flag);\n"
    "#endif\n"
    "\terror = vfs_fstatat(dfd, filename, &stat, flag);",
    expected=3
)
replace_exact(
    "fs/stat.c",
    "\tif (!error)\n\t\terror = cp_new_stat(&stat, statbuf);\n\n\treturn error;",
    "\tif (!error)\n\t\terror = cp_new_stat(&stat, statbuf);\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_newfstat_ret(&fd, &statbuf);\n"
    "#endif\n"
    "\treturn error;"
)
replace_exact(
    "fs/stat.c",
    "SYSCALL_DEFINE2(fstat64, unsigned long, fd, struct stat64 __user *, statbuf)\n"
    "{\n"
    "\tstruct kstat stat;\n"
    "\tint error = vfs_fstat(fd, &stat);\n\n"
    "\tif (!error)\n"
    "\t\terror = cp_new_stat64(&stat, statbuf);\n\n"
    "\treturn error;\n"
    "}",
    "SYSCALL_DEFINE2(fstat64, unsigned long, fd, struct stat64 __user *, statbuf)\n"
    "{\n"
    "\tstruct kstat stat;\n"
    "\tint error = vfs_fstat(fd, &stat);\n\n"
    "\tif (!error)\n"
    "\t\terror = cp_new_stat64(&stat, statbuf);\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_fstat64_ret(&fd, &statbuf);\n"
    "#endif\n"
    "\treturn error;\n"
    "}"
)

# fs/open.c: access control interception.
replace_exact(
    "fs/open.c",
    "SYSCALL_DEFINE3(faccessat, int, dfd, const char __user *, filename, int, mode)\n{",
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "__attribute__((hot))\n"
    "extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user,\n"
    "\t\t\t\tint *mode, int *flags);\n"
    "#endif\n\n"
    "SYSCALL_DEFINE3(faccessat, int, dfd, const char __user *, filename, int, mode)\n{"
)
replace_exact(
    "fs/open.c",
    "\tunsigned int lookup_flags = LOOKUP_FOLLOW;\n\n\tif (mode & ~S_IRWXO)",
    "\tunsigned int lookup_flags = LOOKUP_FOLLOW;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);\n"
    "#endif\n\n"
    "\tif (mode & ~S_IRWXO)"
)

# kernel/reboot.c: ReSukiSU userspace supercall handler.
replace_exact(
    "kernel/reboot.c",
    "SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,\n"
    "\t\tvoid __user *, arg)",
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd,\n"
    "\t\t\t\t  void __user **arg);\n"
    "#endif\n\n"
    "SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,\n"
    "\t\tvoid __user *, arg)"
)
replace_exact(
    "kernel/reboot.c",
    "\tint ret = 0;\n\n\t/* We only trust the superuser with rebooting the system. */",
    "\tint ret = 0;\n"
    "#ifdef CONFIG_KSU_MANUAL_HOOK\n"
    "\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n"
    "#endif\n\n"
    "\t/* We only trust the superuser with rebooting the system. */"
)

# Fail closed if any required hook was not inserted in the expected source file.
checks = {
    "fs/exec.c": ["ksu_handle_execveat"],
    "fs/stat.c": ["ksu_handle_stat", "ksu_handle_newfstat_ret", "ksu_handle_fstat64_ret"],
    "fs/open.c": ["ksu_handle_faccessat"],
    "kernel/reboot.c": ["ksu_handle_sys_reboot"],
}
for filename, symbols in checks.items():
    source = Path(filename).read_text()
    for symbol in symbols:
        if symbol not in source:
            raise SystemExit(f"Required ReSukiSU hook missing after patch: {filename}: {symbol}")

print("ReSukiSU manual hooks applied and verified for Linux 4.14 Sweet.")
