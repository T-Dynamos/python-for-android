from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class Fftw3fRecipe(Recipe):
    version = "3.3.10"
    url = "http://www.fftw.org/fftw-{version}.tar.gz"
    depends = []
    built_libraries = {
        "libfftw3f.so": "installation/lib",
        "libfftw3f_threads.so": "installation/lib",
    }

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        install_dir = join(source_dir, "installation")
        ensure_dir(install_dir)
        env = self.get_recipe_env(arch)
        env["ac_cv_func_clock_gettime"] = "no"

        with current_directory(source_dir):
            configure = sh.Command("./configure")
            shprint(
                configure,
                f"--host={arch.command_prefix}",
                f"--prefix={install_dir}",
                "--enable-float",
                "--enable-threads",
                "--enable-shared",
                "--disable-static",
                "--disable-fortran",
                "--disable-doc",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = Fftw3fRecipe()
