from os.path import join

from pythonforandroid.recipe import Recipe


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
        self.prepend_pkg_config_paths(env, [join(lcms2_install, "lib", "pkgconfig")])
        env["CPPFLAGS"] = (
            env.get("CPPFLAGS", "")
            + f" -I{jpeg_dir} -I{join(lcms2_install, 'include')}"
        )
        env["LDFLAGS"] = (
            env.get("LDFLAGS", "")
            + f" -L{self.ctx.get_libs_dir(arch.arch)} -L{join(lcms2_install, 'lib')}"
        )
        if arch.arch == "arm64-v8a":
            env["CFLAGS"] = env.get("CFLAGS", "") + " -mno-outline-atomics"
            env["CXXFLAGS"] = env.get("CXXFLAGS", "") + " -mno-outline-atomics"
        return env

    def build_arch(self, arch):
        self.build_autotools_installation(
            arch,
            extra_args=(
                "--disable-openmp",
                "--disable-examples",
                "--enable-lcms",
                "--enable-jpeg",
            ),
        )


recipe = LibrawRecipe()
