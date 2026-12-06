from os.path import join

from pythonforandroid.recipe import Recipe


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
        curl_dir = self.get_recipe("libcurl", self.ctx).get_build_dir(arch.arch)
        self.build_cmake_installation(
            arch,
            extra_args=(
                "-DM_LIB=",
                "-DUTILS=OFF",
                "-DTESTS=OFF",
                "-DUSE_CURL=ON",
                f"-DCURL_INCLUDE_DIR={join(curl_dir, 'include')}",
                f"-DCURL_LIBRARY={join(self.ctx.get_libs_dir(arch.arch), 'libcurl.so')}",
            ),
        )


recipe = CfitsioRecipe()
