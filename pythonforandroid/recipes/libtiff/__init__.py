from os.path import join

from pythonforandroid.recipe import Recipe


class LibtiffRecipe(Recipe):
    version = "4.7.0"
    url = "https://download.osgeo.org/libtiff/tiff-{version}.tar.xz"
    depends = ["jpeg"]
    built_libraries = {"libtiff.so": "installation/lib"}

    def build_arch(self, arch):
        jpeg_dir = self.get_recipe("jpeg", self.ctx).get_build_dir(arch.arch)
        jpeg_lib = join(self.ctx.get_libs_dir(arch.arch), "libjpeg.so")
        self.build_cmake_installation(
            arch,
            extra_args=(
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
            ),
        )


recipe = LibtiffRecipe()
