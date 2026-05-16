# 添加项目特定的 ProGuard 规则
# 可以在此处定义需要保留的类和方法

# React Native
-keep class com.facebook.react.** { *; }
-keep class com.facebook.react.bridge.** { *; }
-keep class com.facebook.react.uimanager.** { *; }
-keep class com.facebook.react.modules.core.** { *; }

# 保持 native 方法不被混淆
-keepclasseswithmembernames class * {
    native <methods>;
}

# 保留自定义异常类
-keepattributes Exceptions
-keepattributes InnerClasses
-keepattributes Signature

# 保留枚举
-keepclassmembers enum * {
    public static **[] values();
    public static ** valueOf(java.lang.String);
}

# OkHttp
-dontwarn okhttp3.**
-dontwarn okio.**
-keep class okhttp3.** { *; }
-keep class okio.** { *; }

# Gson
-keepattributes Signature
-keepattributes *Annotation*
-dontwarn sun.misc.**
-keep class com.google.gson.stream.** { *; }
-keep class * implements com.google.gson.TypeAdapterFactory
-keep class * implements com.gson.JsonDeserializer
-keep class com.google.gson.** { *; }

# Axios / 网络库相关
-keep class org.apache.http.** { *; }
-keep class org.apache.commons.codec.** { *; }
-keep class my.** { *; }
-keep class com.loopj.android.http.** { *; }

# 移除日志
-assumenosideeffects class android.util.Log {
    public static boolean isLoggable(java.lang.String, int);
    public static int v(...);
    public static int d(...);
    public static int i(...);
    public static int w(...);
    static int wtf(...);
    public static int e(...);
}
