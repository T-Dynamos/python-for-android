from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class Libexiv2Recipe(Recipe):
    version = "0.28.5"
    url = "https://github.com/Exiv2/exiv2/archive/refs/tags/v{version}.tar.gz"
    depends = ["libexpat", "libiconv"]
    built_libraries = {"libexiv2.so": "installation/lib"}

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_cmake_build")
        install_dir = join(source_dir, "installation")
        toolchain_file = join(
            self.ctx.ndk_dir, "build", "cmake", "android.toolchain.cmake"
        )
        expat_dist = join(
            self.get_recipe("libexpat", self.ctx).get_build_dir(arch.arch),
            "dist",
        )
        libiconv_dir = self.get_recipe("libiconv", self.ctx).get_build_dir(arch.arch)
        libiconv_so = join(self.ctx.get_libs_dir(arch.arch), "libiconv.so")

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
                "-DEXIV2_BUILD_SAMPLES=OFF",
                "-DEXIV2_BUILD_EXIV2_COMMAND=OFF",
                "-DEXIV2_BUILD_UNIT_TESTS=OFF",
                "-DEXIV2_BUILD_DOC=OFF",
                "-DEXIV2_ENABLE_NLS=OFF",
                "-DEXIV2_ENABLE_BROTLI=OFF",
                "-DEXIV2_ENABLE_INIH=OFF",
                "-DEXIV2_ENABLE_CURL=OFF",
                "-DEXIV2_ENABLE_XMP=ON",
                f"-DEXPAT_INCLUDE_DIR={join(expat_dist, 'include')}",
                f"-DEXPAT_LIBRARY={join(expat_dist, 'lib', 'libexpat.so')}",
                f"-DIconv_INCLUDE_DIR={join(libiconv_dir, 'include')}",
                f"-DIconv_LIBRARY={libiconv_so}",
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = Libexiv2Recipe()
