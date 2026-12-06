from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class Libpcre2Recipe(Recipe):
    version = "10.44"
    url = "https://github.com/PCRE2Project/pcre2/releases/download/pcre2-{version}/pcre2-{version}.tar.bz2"
    depends = []
    built_libraries = {
        "libpcre2-8.so": "installation/lib",
        "libpcre2-16.so": "installation/lib",
        "libpcre2-32.so": "installation/lib",
    }

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_cmake_build")
        install_dir = join(source_dir, "installation")
        toolchain_file = join(
            self.ctx.ndk_dir, "build", "cmake", "android.toolchain.cmake"
        )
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
                "-DPCRE2_BUILD_PCRE2_8=ON",
                "-DPCRE2_BUILD_PCRE2_16=ON",
                "-DPCRE2_BUILD_PCRE2_32=ON",
                "-DPCRE2_BUILD_TESTS=OFF",
                "-DPCRE2_BUILD_PCRE2GREP=OFF",
                "-DPCRE2_SUPPORT_JIT=ON",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = Libpcre2Recipe()
