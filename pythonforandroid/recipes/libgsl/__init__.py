from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class GslRecipe(Recipe):
    version = "2.8"
    url = "https://mirrors.kernel.org/gnu/gsl/gsl-{version}.tar.gz"
    depends = []
    built_libraries = {
        "libgsl.so": "installation/lib",
        "libgslcblas.so": "installation/lib",
    }

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        install_dir = join(source_dir, "installation")
        ensure_dir(install_dir)
        env = self.get_recipe_env(arch)

        with current_directory(source_dir):
            configure = sh.Command("./configure")
            shprint(
                configure,
                f"--host={arch.command_prefix}",
                f"--prefix={install_dir}",
                "--enable-shared",
                "--disable-static",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = GslRecipe()
