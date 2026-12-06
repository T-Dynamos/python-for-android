from os.path import join

from pythonforandroid.logger import info, shprint
from pythonforandroid.recipe import MesonRecipe
from pythonforandroid.util import ensure_dir


class LibglibRecipe(MesonRecipe):
    version = "2.82.4"
    url = "https://download.gnome.org/sources/glib/2.82/glib-{version}.tar.xz"
    depends = ["libffi", "libiconv", "libpcre2"]
    skip_python = True
    built_libraries = {
        "libglib-2.0.so": "installation/lib",
        "libgobject-2.0.so": "installation/lib",
        "libgio-2.0.so": "installation/lib",
        "libgmodule-2.0.so": "installation/lib",
        "libgthread-2.0.so": "installation/lib",
    }

    def get_recipe_meson_options(self, arch):
        options = super().get_recipe_meson_options(arch)
        options["binaries"]["pkgconfig"] = "pkg-config"
        options["properties"].pop("sys_root", None)
        options["properties"]["growing_stack"] = False
        options["properties"]["have_strlcpy"] = True
        return options

    def get_recipe_env(self, arch, with_flags_in_cc=True):
        env = super().get_recipe_env(arch, with_flags_in_cc=with_flags_in_cc)
        pcre2_install = join(
            self.get_recipe("libpcre2", self.ctx).get_build_dir(arch.arch),
            "installation",
        )
        libffi_dir = self.get_recipe("libffi", self.ctx).get_build_dir(arch.arch)
        libiconv_dir = self.get_recipe("libiconv", self.ctx).get_build_dir(arch.arch)
        libs_dir = self.ctx.get_libs_dir(arch.arch)
        python_install = self.ctx.get_python_install_dir(arch.arch)

        pkg_paths = [
            join(pcre2_install, "lib", "pkgconfig"),
            join(libffi_dir, arch.arch),
            libffi_dir,
            join(python_install, "lib", "pkgconfig"),
        ]
        existing = env.get("PKG_CONFIG_PATH", "")
        env["PKG_CONFIG_PATH"] = ":".join(pkg_paths + ([existing] if existing else []))
        env["PKG_CONFIG_LIBDIR"] = env["PKG_CONFIG_PATH"]
        env["CFLAGS"] = (
            f"-I{join(libiconv_dir, 'include')} "
            + env.get("CFLAGS", "")
        )
        env["LDFLAGS"] = (
            env.get("LDFLAGS", "")
            + f" -L{libs_dir} -liconv"
        )
        return env

    def build_arch(self, arch):
        super().build_arch(arch)
        source_dir = self.get_build_dir(arch.arch)
        build_dir = join(source_dir, "p4a_meson_build")
        install_dir = join(source_dir, "installation")
        ensure_dir(build_dir)
        env = self.get_recipe_env(arch, with_flags_in_cc=True)
        meson = self.get_meson_command(env)

        info(f"Configuring glib {self.version} for {arch.arch}")
        shprint(
            meson,
            "setup",
            build_dir,
            source_dir,
            "--cross-file",
            "/tmp/android.meson.cross",
            f"--prefix={install_dir}",
            "--libdir=lib",
            "--buildtype=release",
            "-Ddefault_library=shared",
            "-Dintrospection=disabled",
            "-Dlibmount=disabled",
            "-Dselinux=disabled",
            "-Dxattr=false",
            "-Dtests=false",
            "-Dnls=disabled",
            "-Dman-pages=disabled",
            "-Ddocumentation=false",
            "-Dglib_debug=disabled",
            _env=env,
        )
        shprint(meson, "compile", "-C", build_dir, _env=env)
        shprint(meson, "install", "-C", build_dir, _env=env)


recipe = LibglibRecipe()
