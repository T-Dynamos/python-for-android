from pythonforandroid.recipe import MesonRecipe


class Lcms2Recipe(MesonRecipe):
    version = "2.16"
    url = "https://github.com/mm2/Little-CMS/archive/refs/tags/lcms{version}.tar.gz"
    depends = []
    skip_python = True
    built_libraries = {"liblcms2.so": "installation/lib"}

    def get_recipe_meson_options(self, arch):
        return self.configure_cross_pkgconfig_options(
            super().get_recipe_meson_options(arch)
        )

    def build_arch(self, arch):
        super().build_arch(arch)
        self.build_meson_installation(
            arch,
            extra_args=(
                "-Ddefault_library=shared",
                "-Dsamples=false",
                "-Dutils=false",
            ),
        )


recipe = Lcms2Recipe()
