from pythonforandroid.recipe import Recipe


class GslRecipe(Recipe):
    version = "2.8"
    url = "https://mirrors.kernel.org/gnu/gsl/gsl-{version}.tar.gz"
    depends = []
    built_libraries = {
        "libgsl.so": "installation/lib",
        "libgslcblas.so": "installation/lib",
    }

    def build_arch(self, arch):
        self.build_autotools_installation(arch)


recipe = GslRecipe()
