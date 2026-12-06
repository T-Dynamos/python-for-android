from os.path import join

from pythonforandroid.recipe import MesonRecipe


class LibfontconfigRecipe(MesonRecipe):
    version = "2.15.0"
    url = "https://www.freedesktop.org/software/fontconfig/release/fontconfig-{version}.tar.xz"
    depends = ["freetype", "libexpat"]
    skip_python = True
    built_libraries = {"libfontconfig.so": "installation/lib"}

    def get_recipe_meson_options(self, arch):
        return self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch)
        )

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        pkg_paths = (
            self.get_dep_pkg_config_paths(arch, ["freetype"], subdir=join("install", "lib", "pkgconfig"))
            + self.get_dep_pkg_config_paths(arch, ["libexpat"], subdir=join("dist", "lib", "pkgconfig"))
        )
        return self.prepend_pkg_config_paths(env, pkg_paths)

    def build_arch(self, arch):
        super().build_arch(arch)
        self.build_meson_installation(
            arch,
            extra_args=(
                "-Ddefault_library=shared",
                "-Ddoc=disabled",
                "-Dtests=disabled",
                "-Dtools=disabled",
                "-Dnls=disabled",
                "-Dcache-build=disabled",
            ),
        )


recipe = LibfontconfigRecipe()
