from os.path import join

from pythonforandroid.recipe import Recipe


class Libexiv2Recipe(Recipe):
    version = "0.28.5"
    url = "https://github.com/Exiv2/exiv2/archive/refs/tags/v{version}.tar.gz"
    depends = ["libexpat", "libiconv"]
    built_libraries = {"libexiv2.so": "installation/lib"}

    def build_arch(self, arch):
        expat_dist = join(
            self.get_recipe("libexpat", self.ctx).get_build_dir(arch.arch),
            "dist",
        )
        libiconv_dir = self.get_recipe("libiconv", self.ctx).get_build_dir(arch.arch)
        self.build_cmake_installation(
            arch,
            extra_args=(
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
                f"-DIconv_LIBRARY={join(self.ctx.get_libs_dir(arch.arch), 'libiconv.so')}",
            ),
        )


recipe = Libexiv2Recipe()
