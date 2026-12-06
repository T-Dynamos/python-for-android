from os.path import join

from pythonforandroid.logger import info, shprint
from pythonforandroid.recipe import MesonRecipe
from pythonforandroid.util import ensure_dir


class LibpangoRecipe(MesonRecipe):
    version = "1.54.0"
    url = "https://download.gnome.org/sources/pango/1.54/pango-{version}.tar.xz"
    depends = ["libglib", "libcairo", "harfbuzz", "freetype", "libfribidi", "libfontconfig"]
    skip_python = True
    built_libraries = {
        "libpango-1.0.so": "installation/lib",
        "libpangocairo-1.0.so": "installation/lib",
        "libpangoft2-1.0.so": "installation/lib",
    }

    def get_recipe_meson_options(self, arch):
        options = super().get_recipe_meson_options(arch)
        options["binaries"]["pkgconfig"] = "pkg-config"
        options["properties"].pop("sys_root", None)
        return options

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        glib_install = join(
            self.get_recipe("libglib", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        pcre2_install = join(
            self.get_recipe("libpcre2", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        cairo_install = join(
            self.get_recipe("libcairo", self.ctx).get_build_dir(arch.arch),
            "install",
        )
        fribidi_install = join(
            self.get_recipe("libfribidi", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        freetype_install = join(
            self.get_recipe("freetype", self.ctx).get_build_dir(arch.arch),
            "install",
        )
        harfbuzz_dir = self.get_recipe("harfbuzz", self.ctx).get_build_dir(arch.arch)
        fontconfig_install = join(
            self.get_recipe("libfontconfig", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        expat_install = join(
            self.get_recipe("libexpat", self.ctx).get_build_dir(arch.arch),
            "dist",
        )

        pkg_paths = [
            join(glib_install, "lib", "pkgconfig"),
            join(pcre2_install, "lib", "pkgconfig"),
            join(libffi_dir, arch.arch),
            libffi_dir,
            join(cairo_install, "lib", "pkgconfig"),
            join(fribidi_install, "lib", "pkgconfig"),
            join(freetype_install, "lib", "pkgconfig"),
            join(fontconfig_install, "lib", "pkgconfig"),
            join(expat_install, "lib", "pkgconfig"),
            join(harfbuzz_dir, "src"),
        ]
        existing = env.get("PKG_CONFIG_PATH", "")
        env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
        env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]
        hb_src = join(harfbuzz_dir, "src")
        env["CFLAGS"] = env.get("CFLAGS", "") + f" -I{hb_src}"
        env["CXXFLAGS"] = env.get("CXXFLAGS", "") + f" -I{hb_src}"
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_meson_build")
        install_dir = join(source_dir, "installation")
        ensure_dir(build_dir)
        env = self.get_recipe_env(arch, with_flags_in_cc=True)
        meson = self.get_meson_command(env)

        info(f"Configuring pango {self.version} for {arch.arch}")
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
            "--wrap-mode=nodownload",
            "-Ddefault_library=shared",
            "-Dintrospection=disabled",
            "-Dbuild-testsuite=false",
            "-Dbuild-examples=false",
            "-Dxft=disabled",
            "-Dlibthai=disabled",
            _env=env,
        )
        shprint(meson, "compile", "-C", build_dir, _env=env)
        shprint(meson, "install", "-C", build_dir, _env=env)


recipe = LibpangoRecipe()
