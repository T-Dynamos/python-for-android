from os.path import join

from pythonforandroid.recipe import MesonRecipe


class LibglibRecipe(MesonRecipe):
    version = "2.82.4"
    url = "https://download.gnome.org/sources/glib/2.82/glib-{version}.tar.xz"
    depends = ["libffi", "libiconv", "libpcre2"]
    skip_python = True
    built_libraries = {
        "libglib-2.0.so": "installation/lib",
        "libgobject-2.0.so": "installation/lib",
        "libgio-2.0.so": "installation/lib",
        "libgmodule-2.0.so": "installation/lib",
        "libgthread-2.0.so": "installation/lib",
        "libintl.so": "installation/lib",
    }

    def get_recipe_meson_options(self, arch):
        options = self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch)
        )
        options["properties"]["growing_stack"] = False
        options["properties"]["have_strlcpy"] = True
        return options

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        libiconv_dir = self.get_recipe("libiconv", self.ctx).get_build_dir(arch.arch)
        python_install = self.ctx.get_python_install_dir(arch.arch)

        pkg_paths = self.get_dep_pkg_config_paths(arch, ["libpcre2"]) + [
            join(libffi_dir, arch.arch),
            libffi_dir,
            join(python_install, "lib", "pkgconfig"),
        ]
        self.prepend_pkg_config_paths(env, pkg_paths)
        env["CFLAGS"] = f"-I{join(libiconv_dir, 'include')} " + env.get("CFLAGS", "")
        env["LDFLAGS"] = env.get("LDFLAGS", "") + f" -L{self.ctx.get_libs_dir(arch.arch)} -liconv"
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        self.build_meson_installation(
            arch,
            extra_args=(
                "-Ddefault_library=shared",
                "-Dintrospection=disabled",
                "-Dlibmount=disabled",
                "-Dselinux=disabled",
                "-Dxattr=false",
                "-Dtests=false",
                "-Dnls=disabled",
                "-Dman-pages=disabled",
                "-Ddocumentation=false",
                "-Dglib_debug=disabled",
            ),
        )


recipe = LibglibRecipe()
