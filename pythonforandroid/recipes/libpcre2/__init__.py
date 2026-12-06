from pythonforandroid.recipe import Recipe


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
        self.build_cmake_installation(
            arch,
            extra_args=(
                "-DPCRE2_BUILD_PCRE2_8=ON",
                "-DPCRE2_BUILD_PCRE2_16=ON",
                "-DPCRE2_BUILD_PCRE2_32=ON",
                "-DPCRE2_BUILD_TESTS=OFF",
                "-DPCRE2_BUILD_PCRE2GREP=OFF",
                "-DPCRE2_SUPPORT_JIT=ON",
            ),
        )


recipe = Libpcre2Recipe()
