from os.path import join

from pythonforandroid.recipe import Recipe


class Libgit2Recipe(Recipe):
    version = "1.9.0"
    url = "https://github.com/libgit2/libgit2/archive/refs/tags/v{version}.tar.gz"
    depends = ["openssl", "libpcre2"]
    built_libraries = {"libgit2.so": "installation/lib"}

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        self.prepend_pkg_config_paths(
            env, self.get_dep_pkg_config_paths(arch, ["libpcre2"])
        )
        return env

    def build_arch(self, arch):
        openssl_dir = self.get_recipe("openssl", self.ctx).get_build_dir(arch.arch)
        pcre2_install = join(
            self.get_recipe("libpcre2", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        self.build_cmake_installation(
            arch,
            extra_args=(
                "-DBUILD_TESTS=OFF",
                "-DBUILD_CLI=OFF",
                "-DUSE_SSH=OFF",
                "-DREGEX_BACKEND=pcre2",
                f"-DPCRE2_INCLUDE_DIR={join(pcre2_install, 'include')}",
                f"-DPCRE2_LIBRARY={join(pcre2_install, 'lib', 'libpcre2-8.so')}",
                f"-DOPENSSL_ROOT_DIR={openssl_dir}",
                f"-DOPENSSL_INCLUDE_DIR={join(openssl_dir, 'include')}",
                f"-DOPENSSL_SSL_LIBRARY={join(openssl_dir, 'libssl.so')}",
                f"-DOPENSSL_CRYPTO_LIBRARY={join(openssl_dir, 'libcrypto.so')}",
            ),
        )


recipe = Libgit2Recipe()
