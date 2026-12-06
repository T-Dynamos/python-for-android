import glob
import os
import shutil
from os.path import join

import sh

from pythonforandroid.logger import info, shprint
from pythonforandroid.recipe import MesonRecipe
from pythonforandroid.util import current_directory, ensure_dir


class SirilRecipe(MesonRecipe):
    version = "master"
    url = "git+https://gitlab.com/free-astro/siril.git"
    depends = [
        "numpy",
        "libglib",
        "libcairo",
        "libpango",
        "libgdk_pixbuf",
        "libgsl",
        "liblcms2",
        "libfftw3f",
        "libcfitsio",
        "opencv",
        "libcurl",
        "sqlite3",
        "png",
        "jpeg",
        "libtiff",
        "libraw",
        "libexiv2",
        "libgit2",
        "ffmpeg",
    ]
    skip_python = True
    patches = ["android.patch"]
    built_libraries = {"libsiril-clibin.so": "installation/bin"}

    _INSTALLATION_PC_DEPS = (
        "libglib",
        "libpcre2",
        "libgsl",
        "liblcms2",
        "libfftw3f",
        "libcfitsio",
        "libgdk_pixbuf",
        "libpango",
        "libfontconfig",
        "libfribidi",
        "libtiff",
        "libraw",
        "libexiv2",
        "libgit2",
    )

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        with current_directory(source_dir):
            if os.path.exists(".git"):
                info("Initializing siril git submodules")
                shprint(sh.git, "submodule", "update", "--init", "--recursive")

    def get_recipe_meson_options(self, arch):
        return self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch),
            extra_binaries={
                "cmake": "cmake",
                "glib-compile-resources": "/usr/bin/glib-compile-resources",
            },
        )

    def _ensure_zlib_pc_shim(self, arch):
        """Provide a minimal zlib.pc for Android NDK sysroot libz."""
        pc_shim_dir = join(self.get_build_dir(arch.arch), "p4a_pkgconfig")
        ensure_dir(pc_shim_dir)
        with open(join(pc_shim_dir, "zlib.pc"), "w") as f:
            f.write(
                "Name: zlib\n"
                "Description: zlib compression library\n"
                "Version: 1.3.1\n"
                "Libs: -lz\n"
            )
        return pc_shim_dir

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        cairo_dir = self.get_recipe("libcairo", self.ctx).get_build_dir(arch.arch)
        hb_src = join(
            self.get_recipe("harfbuzz", self.ctx).get_build_dir(arch.arch), "src"
        )
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        sqlite_dir = self.get_recipe("sqlite3", self.ctx).get_build_dir(arch.arch)

        pkg_paths = (
            self.get_dep_pkg_config_paths(arch, self._INSTALLATION_PC_DEPS)
            + self.get_dep_pkg_config_paths(
                arch, ["libcairo", "freetype"], subdir=join("install", "lib", "pkgconfig")
            )
            + self.get_dep_pkg_config_paths(
                arch, ["libexpat"], subdir=join("dist", "lib", "pkgconfig")
            )
            + self.get_dep_pkg_config_paths(
                arch, ["ffmpeg", "libcurl"], subdir=join("lib", "pkgconfig")
            )
            + self.get_dep_pkg_config_paths(arch, ["png", "jpeg", "sqlite3", "libcurl", "openssl"], subdir="")
            + self.get_dep_pkg_config_paths(arch, ["opencv"], subdir=join("build", "unix-install"))
            + [
                hb_src,
                join(libffi_dir, arch.arch),
                libffi_dir,
                self._ensure_zlib_pc_shim(arch),
            ]
        )
        self.prepend_pkg_config_paths(env, pkg_paths)

        cairo_inc = join(cairo_dir, "install", "include")
        libs_dir = self.ctx.get_libs_dir(arch.arch)
        extra_inc = f" -I{cairo_inc} -I{hb_src} -I{sqlite_dir}"
        env["ANDROID_NDK"] = self.ctx.ndk_dir
        env["CFLAGS"] = env.get("CFLAGS", "") + extra_inc
        env["CXXFLAGS"] = env.get("CXXFLAGS", "") + extra_inc
        env["LDFLAGS"] = (
            env.get("LDFLAGS", "")
            + f" -L{libs_dir} -Wl,-rpath-link,{libs_dir} -Wl,--allow-shlib-undefined"
        )
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        install_dir = self.build_meson_installation(
            arch,
            clean=True,
            extra_args=(
                "-Dgtk=false",
                "-Dopenmp=true",
                "-Dexiv2=true",
                "-Dlibgit2=true",
                "-Dlibraw=true",
                "-Dlibtiff=true",
                "-Dlibjpeg=true",
                "-Dlibpng=true",
                "-Dffmpeg=true",
                "-Dlibcurl=true",
                "-Dsqlite=true",
                "-Dlibjxl=false",
                "-Dlibheif=false",
                "-DlibXISF=false",
                "-Dffms2=false",
                "-Dcriterion=false",
            ),
        )

        cli_bin = join(install_dir, "bin", "siril-cli")
        cli_so = join(install_dir, "bin", "libsiril-clibin.so")
        if os.path.exists(cli_bin):
            shutil.copy2(cli_bin, cli_so)

    def install_libraries(self, arch):
        super().install_libraries(arch)
        # Bundle NDK libomp.so for OpenMP multithreading on Android
        ndk_arch_map = {
            "arm64-v8a": "aarch64",
            "armeabi-v7a": "arm",
            "x86_64": "x86_64",
            "x86": "i386",
        }
        ndk_arch = ndk_arch_map.get(arch.arch)
        if ndk_arch:
            matches = glob.glob(
                join(
                    self.ctx.ndk_dir,
                    "toolchains",
                    "llvm",
                    "prebuilt",
                    "*",
                    "lib",
                    "clang",
                    "*",
                    "lib",
                    "linux",
                    ndk_arch,
                    "libomp.so",
                )
            )
            if matches:
                shutil.copy2(matches[0], join(self.ctx.get_libs_dir(arch.arch), "libomp.so"))

        # Always copy sirilpy into the active dist's site-packages (even if build_arch was cached)
        sirilpy_src = join(self.get_build_dir(arch.arch), "python_module", "sirilpy")
        sirilpy_dst = join(self.ctx.get_site_packages_dir(arch), "sirilpy")
        if os.path.exists(sirilpy_src):
            info(f"Installing sirilpy into {sirilpy_dst}")
            shutil.rmtree(sirilpy_dst, ignore_errors=True)
            shutil.copytree(sirilpy_src, sirilpy_dst)


recipe = SirilRecipe()
