from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class LibtiffRecipe(Recipe):
    version = "4.7.0"
    url = "https://download.osgeo.org/libtiff/tiff-{version}.tar.xz"
    depends = ["jpeg"]
    built_libraries = {"libtiff.so": "installation/lib"}

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_cmake_build")
        install_dir = join(source_dir, "installation")
        toolchain_file = join(
            self.ctx.ndk_dir, "build", "cmake", "android.toolchain.cmake"
        )
        jpeg_dir = self.get_recipe("jpeg", self.ctx).get_build_dir(arch.arch)
        jpeg_lib = join(self.ctx.get_libs_dir(arch.arch), "libjpeg.so")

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
                "-Dtiff-tools=OFF",
                "-Dtiff-tests=OFF",
                "-Dtiff-contrib=OFF",
                "-Dtiff-docs=OFF",
                "-Dtiff-opengl=OFF",
                "-Dwebp=OFF",
                "-Dzstd=OFF",
                "-Dlzma=OFF",
                f"-DJPEG_INCLUDE_DIR={jpeg_dir}",
                f"-DJPEG_LIBRARY={jpeg_lib}",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = LibtiffRecipe()
