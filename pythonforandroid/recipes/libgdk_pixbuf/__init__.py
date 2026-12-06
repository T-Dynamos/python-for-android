from os.path import join

from pythonforandroid.logger import info, shprint
from pythonforandroid.recipe import MesonRecipe
from pythonforandroid.util import ensure_dir


class LibgdkPixbufRecipe(MesonRecipe):
    version = "2.42.12"
    url = "https://download.gnome.org/sources/gdk-pixbuf/2.42/gdk-pixbuf-{version}.tar.xz"
    depends = ["libglib", "png", "jpeg"]
    skip_python = True
    built_libraries = {"libgdk_pixbuf-2.0.so": "installation/lib"}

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
        png_dir = self.get_recipe("png", self.ctx).get_build_dir(arch.arch)
        jpeg_dir = self.get_recipe("jpeg", self.ctx).get_build_dir(arch.arch)

        pkg_paths = [
            join(glib_install, "lib", "pkgconfig"),
            join(pcre2_install, "lib", "pkgconfig"),
            join(libffi_dir, arch.arch),
            libffi_dir,
            png_dir,
            jpeg_dir,
        ]
        existing = env.get("PKG_CONFIG_PATH", "")
        env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
        env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_meson_build")
        install_dir = join(source_dir, "installation")
        ensure_dir(build_dir)
        env = self.get_recipe_env(arch, with_flags_in_cc=True)
        meson = self.get_meson_command(env)

        info(f"Configuring gdk-pixbuf {self.version} for {arch.arch}")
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
            "-Dgtk_doc=false",
            "-Dintrospection=disabled",
            "-Dgio_sniffing=false",
            "-Dtiff=disabled",
            "-Dman=false",
            "-Dtests=false",
            "-Dinstalled_tests=false",
            _env=env,
        )
        shprint(meson, "compile", "-C", build_dir, _env=env)
        shprint(meson, "install", "-C", build_dir, _env=env)


recipe = LibgdkPixbufRecipe()
