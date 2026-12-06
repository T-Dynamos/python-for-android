from os.path import join

from pythonforandroid.recipe import MesonRecipe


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
        return self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch)
        )

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        harfbuzz_src = join(
            self.get_recipe("harfbuzz", self.ctx).get_build_dir(arch.arch), "src"
        )
        pkg_paths = (
            self.get_dep_pkg_config_paths(
                arch, ["libglib", "libpcre2", "libfribidi", "libfontconfig"]
            )
            + self.get_dep_pkg_config_paths(
                arch, ["libcairo", "freetype"], subdir=join("install", "lib", "pkgconfig")
            )
            + self.get_dep_pkg_config_paths(
                arch, ["libexpat"], subdir=join("dist", "lib", "pkgconfig")
            )
            + [join(libffi_dir, arch.arch), libffi_dir, harfbuzz_src]
        )
        self.prepend_pkg_config_paths(env, pkg_paths)
        env["CFLAGS"] = env.get("CFLAGS", "") + f" -I{harfbuzz_src}"
        env["CXXFLAGS"] = env.get("CXXFLAGS", "") + f" -I{harfbuzz_src}"
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        self.build_meson_installation(
            arch,
            extra_args=(
                "--wrap-mode=nodownload",
                "-Ddefault_library=shared",
                "-Dintrospection=disabled",
                "-Dbuild-testsuite=false",
                "-Dbuild-examples=false",
                "-Dxft=disabled",
                "-Dlibthai=disabled",
            ),
        )


recipe = LibpangoRecipe()
