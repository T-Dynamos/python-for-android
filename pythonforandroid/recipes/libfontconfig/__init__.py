from os.path import join

from pythonforandroid.logger import info, shprint
from pythonforandroid.recipe import MesonRecipe
from pythonforandroid.util import ensure_dir


class LibfontconfigRecipe(MesonRecipe):
    version = "2.15.0"
    url = "https://www.freedesktop.org/software/fontconfig/release/fontconfig-{version}.tar.xz"
    depends = ["freetype", "libexpat"]
    skip_python = True
    built_libraries = {"libfontconfig.so": "installation/lib"}

    def get_recipe_meson_options(self, arch):
        options = super().get_recipe_meson_options(arch)
        options["binaries"]["pkgconfig"] = "pkg-config"
        options["properties"].pop("sys_root", None)
        return options

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        freetype_install = join(
            self.get_recipe("freetype", self.ctx).get_build_dir(arch.arch),
            "install",
        )
        expat_install = join(
            self.get_recipe("libexpat", self.ctx).get_build_dir(arch.arch),
            "dist",
        )
        pkg_paths = [
            join(freetype_install, "lib", "pkgconfig"),
            join(expat_install, "lib", "pkgconfig"),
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

        info(f"Configuring fontconfig {self.version} for {arch.arch}")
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
            "-Ddefault_library=shared",
            "-Ddoc=disabled",
            "-Dtests=disabled",
            "-Dtools=disabled",
            "-Dnls=disabled",
            "-Dcache-build=disabled",
            _env=env,
        )
        shprint(meson, "compile", "-C", build_dir, _env=env)
        shprint(meson, "install", "-C", build_dir, _env=env)


recipe = LibfontconfigRecipe()
