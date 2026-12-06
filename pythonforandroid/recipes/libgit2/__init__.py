from multiprocessing import cpu_count
from os.path import join

import sh

from pythonforandroid.logger import shprint
from pythonforandroid.recipe import Recipe
from pythonforandroid.util import current_directory, ensure_dir


class Libgit2Recipe(Recipe):
    version = "1.9.0"
    url = "https://github.com/libgit2/libgit2/archive/refs/tags/v{version}.tar.gz"
    depends = ["openssl", "libpcre2"]
    built_libraries = {"libgit2.so": "installation/lib"}

    def build_arch(self, arch):
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_cmake_build")
        install_dir = join(source_dir, "installation")
        toolchain_file = join(
            self.ctx.ndk_dir, "build", "cmake", "android.toolchain.cmake"
        )
        openssl_recipe = self.get_recipe("openssl", self.ctx)
        openssl_dir = openssl_recipe.get_build_dir(arch.arch)
        pcre2_install = join(
            self.get_recipe("libpcre2", self.ctx).get_build_dir(arch.arch),
            "installation",
        )

        ensure_dir(build_dir)
        with current_directory(build_dir):
            env = self.get_recipe_env(arch)
            pkg_paths = [join(pcre2_install, "lib", "pkgconfig")]
            existing = env.get("PKG_CONFIG_PATH", "")
            env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
            env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]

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
                _env=env,
            )
            shprint(sh.make, f"-j{cpu_count()}", _env=env)
            shprint(sh.make, "install", _env=env)


recipe = Libgit2Recipe()
