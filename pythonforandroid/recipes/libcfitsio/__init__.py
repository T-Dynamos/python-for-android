from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class CfitsioRecipe(Recipe):
    version = "4.7.0"
    url = "https://github.com/HEASARC/cfitsio/archive/refs/tags/cfitsio-{version}.tar.gz"
    depends = ["libcurl"]
    built_libraries = {"libcfitsio.so": "installation/lib"}

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        env["LDFLAGS"] = env.get("LDFLAGS", "") + " -lm"
        return env

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_cmake_build")
        install_dir = join(source_dir, "installation")
        toolchain_file = join(
            self.ctx.ndk_dir, "build", "cmake", "android.toolchain.cmake"
        )
        curl_dir = self.get_recipe("libcurl", self.ctx).get_build_dir(arch.arch)
        curl_inc = join(curl_dir, "include")
        curl_lib = join(self.ctx.get_libs_dir(arch.arch), "libcurl.so")

        ensure_dir(build_dir)
        with current_directory(build_dir):
            env = self.get_recipe_env(arch)
            shprint(
                sh.cmake,
                source_dir,
                f"-DANDROID_ABI={arch.arch}",
                f"-DANDROID_NATIVE_API_LEVEL={self.ctx.ndk_api}",
                f"-DCMAKE_TOOLCHAIN_FILE={toolchain_file}",
                f"-DCMAKE_INSTALL_PREFIX={install_dir}",
                "-DCMAKE_INSTALL_LIBDIR=lib",
                "-DCMAKE_BUILD_TYPE=Release",
                "-DBUILD_SHARED_LIBS=ON",
                "-DM_LIB=",
                "-DUTILS=OFF",
                "-DTESTS=OFF",
                "-DUSE_CURL=ON",
                f"-DCURL_INCLUDE_DIR={curl_inc}",
                f"-DCURL_LIBRARY={curl_lib}",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = CfitsioRecipe()
