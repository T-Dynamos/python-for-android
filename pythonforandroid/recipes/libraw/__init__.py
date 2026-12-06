from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class LibrawRecipe(Recipe):
    version = "0.21.3"
    url = "https://www.libraw.org/data/LibRaw-{version}.tar.gz"
    depends = ["jpeg", "liblcms2"]
    built_libraries = {
        "libraw.so": "installation/lib",
        "libraw_r.so": "installation/lib",
    }

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        jpeg_dir = self.get_recipe("jpeg", self.ctx).get_build_dir(arch.arch)
        lcms2_install = join(
            self.get_recipe("liblcms2", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        libs_dir = self.ctx.get_libs_dir(arch.arch)

        pkg_paths = [join(lcms2_install, "lib", "pkgconfig")]
        existing = env.get("PKG_CONFIG_PATH", "")
        env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
        env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]
        env["CPPFLAGS"] = (
            env.get("CPPFLAGS", "")
            + f" -I{jpeg_dir} -I{join(lcms2_install, 'include')}"
        )
        env["LDFLAGS"] = (
            env.get("LDFLAGS", "")
            + f" -L{libs_dir} -L{join(lcms2_install, 'lib')}"
        )
        return env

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
                "--disable-openmp",
                "--disable-examples",
                "--enable-lcms",
                "--enable-jpeg",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = LibrawRecipe()
