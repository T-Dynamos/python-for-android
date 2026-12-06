from pythonforandroid.recipe import Recipe


class Fftw3fRecipe(Recipe):
    version = "3.3.10"
    url = "http://www.fftw.org/fftw-{version}.tar.gz"
    depends = []
    built_libraries = {
        "libfftw3f.so": "installation/lib",
        "libfftw3f_threads.so": "installation/lib",
    }

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        env["ac_cv_func_clock_gettime"] = "no"
        return env

    def build_arch(self, arch):
        self.build_autotools_installation(
            arch,
            extra_args=(
                "--enable-float",
                "--enable-threads",
                "--disable-fortran",
                "--disable-doc",
            ),
        )


recipe = Fftw3fRecipe()
