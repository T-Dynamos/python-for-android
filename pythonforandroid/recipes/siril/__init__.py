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

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        with current_directory(source_dir):
            if os.path.exists(".git"):
                info("Initializing siril git submodules")
                shprint(sh.git, "submodule", "update", "--init", "--recursive")

    def get_recipe_meson_options(self, arch):
        options = super().get_recipe_meson_options(arch)
        options["binaries"]["pkgconfig"] = "pkg-config"
        options["binaries"]["cmake"] = "cmake"
        options["binaries"]["glib-compile-resources"] = "/usr/bin/glib-compile-resources"
        options["properties"].pop("sys_root", None)
        return options

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        pkg_paths = []
        for dep in (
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
            "opencv",
        ):
            dep_dir = self.get_recipe(dep, self.ctx).get_build_dir(arch.arch)
            pkg_paths.append(join(dep_dir, "installation", "lib", "pkgconfig"))

        cairo_dir = self.get_recipe("libcairo", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(cairo_dir, "install", "lib", "pkgconfig"))
        ft_dir = self.get_recipe("freetype", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(ft_dir, "install", "lib", "pkgconfig"))
        expat_dir = self.get_recipe("libexpat", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(expat_dir, "dist", "lib", "pkgconfig"))
        hb_dir = self.get_recipe("harfbuzz", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(hb_dir, "src"))
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        pkg_paths.extend([join(libffi_dir, arch.arch), libffi_dir])
        for flat_dep in ("png", "jpeg"):
            pkg_paths.append(self.get_recipe(flat_dep, self.ctx).get_build_dir(arch.arch))
        ffmpeg_dir = self.get_recipe("ffmpeg", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(ffmpeg_dir, "lib", "pkgconfig"))
        curl_dir = self.get_recipe("libcurl", self.ctx).get_build_dir(arch.arch)
        pkg_paths.extend([curl_dir, join(curl_dir, "lib", "pkgconfig")])
        sqlite_dir = self.get_recipe("sqlite3", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(sqlite_dir)
        opencv_dir = self.get_recipe("opencv", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(join(opencv_dir, "build", "unix-install"))
        openssl_dir = self.get_recipe("openssl", self.ctx).get_build_dir(arch.arch)
        pkg_paths.append(openssl_dir)

        # Android NDK provides libz in sysroot without zlib.pc
        pc_shim_dir = join(self.get_build_dir(arch.arch), "p4a_pkgconfig")
        ensure_dir(pc_shim_dir)
        with open(join(pc_shim_dir, "zlib.pc"), "w") as f:
            f.write(
                "Name: zlib\n"
                "Description: zlib compression library\n"
                "Version: 1.3.1\n"
                "Libs: -lz\n"
            )
        pkg_paths.append(pc_shim_dir)

        existing = env.get("PKG_CONFIG_PATH", "")
        env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
        env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]
        env["ANDROID_NDK"] = self.ctx.ndk_dir
        cairo_inc = join(cairo_dir, "install", "include")
        hb_inc = join(hb_dir, "src")
        libs_dir = self.ctx.get_libs_dir(arch.arch)
        env["CFLAGS"] = env.get("CFLAGS", "") + f" -I{cairo_inc} -I{hb_inc} -I{sqlite_dir}"
        env["CXXFLAGS"] = env.get("CXXFLAGS", "") + f" -I{cairo_inc} -I{hb_inc} -I{sqlite_dir}"
        env["LDFLAGS"] = (
            env.get("LDFLAGS", "")
            + f" -L{libs_dir} -Wl,-rpath-link,{libs_dir} -Wl,--allow-shlib-undefined"
        )
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_meson_build")
        install_dir = join(source_dir, "installation")
        shutil.rmtree(build_dir, ignore_errors=True)
        ensure_dir(build_dir)
        env = self.get_recipe_env(arch, with_flags_in_cc=True)
        meson = self.get_meson_command(env)

        info(f"Configuring siril (headless) for {arch.arch}")
        shprint(
            meson,
            "setup",
            build_dir,
            source_dir,
            "--cross-file",
            "/tmp/android.meson.cross",
            f"--prefix={install_dir}",
            "--libdir=lib",
            "--buildtype=release",
            "-Dgtk=false",
            "-Dopenmp=false",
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
            _env=env,
        )
        shprint(meson, "compile", "-C", build_dir, _env=env)
        shprint(meson, "install", "-C", build_dir, _env=env)

        cli_bin = join(install_dir, "bin", "siril-cli")
        cli_so = join(install_dir, "bin", "libsiril-clibin.so")
        if os.path.exists(cli_bin):
            shutil.copy2(cli_bin, cli_so)

        # Install bundled sirilpy pure-Python module into target site-packages
        sirilpy_src = join(source_dir, "python_module", "sirilpy")
        sirilpy_dst = join(self.ctx.get_site_packages_dir(arch), "sirilpy")
        if os.path.exists(sirilpy_src):
            info(f"Installing sirilpy into {sirilpy_dst}")
            shutil.rmtree(sirilpy_dst, ignore_errors=True)
            shutil.copytree(sirilpy_src, sirilpy_dst)


recipe = SirilRecipe()
