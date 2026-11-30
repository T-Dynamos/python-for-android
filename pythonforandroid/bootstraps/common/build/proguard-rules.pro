# Keep Kivy, SDL3, and PyJNIus entrypoints and JNI callbacks
-keep class org.kivy.** { *; }
-keep class org.libsdl.** { *; }
-keep class org.jnius.** { *; }
-keep class org.renpy.** { *; }

# Keep app Java classes and PyJNIus-accessed callbacks/listeners
-keep class moon.vibeflick.** { *; }

# Keep @JavascriptInterface methods for WebView bridges
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}

# Avoid R8 failing on optional/reflection references
-dontwarn org.kivy.**
-dontwarn org.libsdl.**
-dontwarn org.jnius.**
