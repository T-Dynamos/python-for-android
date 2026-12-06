from os.path import join

from pythonforandroid.recipe import MesonRecipe


class LibgdkPixbufRecipe(MesonRecipe):
    version = "2.42.12"
    url = "https://download.gnome.org/sources/gdk-pixbuf/2.42/gdk-pixbuf-{version}.tar.xz"
    depends = ["libglib", "png", "jpeg"]
    skip_python = True
    built_libraries = {"libgdk_pixbuf-2.0.so": "installation/lib"}

    def get_recipe_meson_options(self, arch):
        return self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch)
        )

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        pkg_paths = (
            self.get_dep_pkg_config_paths(arch, ["libglib", "libpcre2"])
            + [join(libffi_dir, arch.arch), libffi_dir]
            + self.get_dep_pkg_config_paths(arch, ["png", "jpeg"], subdir="")
        )
        return self.prepend_pkg_config_paths(env, pkg_paths)

    def build_arch(self, arch):
        super().build_arch(arch)
        self.build_meson_installation(
            arch,
            extra_args=(
                "--wrap-mode=nodownload",
                "-Ddefault_library=shared",
                "-Dgtk_doc=false",
                "-Dintrospection=disabled",
                "-Dgio_sniffing=false",
                "-Dtiff=disabled",
                "-Dman=false",
                "-Dtests=false",
                "-Dinstalled_tests=false",
            ),
        )


recipe = LibgdkPixbufRecipe()
