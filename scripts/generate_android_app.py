import os
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "itsAhmedMamdouh/nothing-icon-pack")
WALLPAPERS_URL = f"https://raw.githubusercontent.com/{REPO}/main/wallpapers/wallpapers.json"

FILES = {}

FILES["settings.gradle.kts"] = r"""pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "Nothing"
include(":app")
"""

FILES["build.gradle.kts"] = r"""plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
"""

FILES["gradle.properties"] = r"""org.gradle.jvmargs=-Xmx4096m -XX:MaxMetaspaceSize=1024m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
"""

FILES["app/proguard-rules.pro"] = r"""-keep class com.nothing.adaptive.icons.** { *; }
"""

FILES["app/build.gradle.kts"] = r"""plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.nothing.adaptive.icons"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.nothing.adaptive.icons"
        minSdk = 26
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    signingConfigs {
        create("release") {
            val ksPath = System.getenv("KEYSTORE_PATH")
            if (!ksPath.isNullOrBlank() && file(ksPath).exists()) {
                storeFile = file(ksPath)
                storePassword = System.getenv("KEYSTORE_PASSWORD") ?: "nothing123"
                keyAlias = System.getenv("KEY_ALIAS") ?: "nothing"
                keyPassword = System.getenv("KEY_PASSWORD") ?: "nothing123"
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            val ksPath = System.getenv("KEYSTORE_PATH")
            signingConfig = if (!ksPath.isNullOrBlank() && file(ksPath).exists()) {
                signingConfigs.getByName("release")
            } else {
                signingConfigs.getByName("debug")
            }
        }
        debug {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")
    implementation("com.github.bumptech.glide:glide:4.16.0")
}
"""

FILES["app/src/main/AndroidManifest.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.SET_WALLPAPER" />
    <uses-permission android:name="android.permission.SET_WALLPAPER_HINTS" />
    <uses-permission
        android:name="android.permission.QUERY_ALL_PACKAGES"
        tools:ignore="QueryAllPackagesPermission" />

    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="false"
        android:theme="@style/Theme.NothingIcons">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:windowSoftInputMode="adjustPan">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

            <!-- Smart Launcher 6 -->
            <intent-filter>
                <action android:name="ginlemon.smartlauncher.THEMES" />
                <action android:name="ginlemon.smartlauncher.BUBBLESTYLE" />
                <action android:name="ginlemon.smartlauncher.BUBBLEICONS" />
                <action android:name="ginlemon.smartlauncher.CLOCKS" />
                <action android:name="ginlemon.smartlauncher.CLOCKFONTS" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>

            <!-- Standard Icon Pack Intents (Nova, Lawnchair, ADW, Apex, Niagara, etc.) -->
            <intent-filter>
                <action android:name="org.adw.launcher.THEMES" />
                <action android:name="com.novalauncher.THEME" />
                <action android:name="com.teslacoilsw.launcher.THEME" />
                <action android:name="com.anddoes.launcher.THEME" />
                <action android:name="com.gau.go.launcherex.theme" />
                <action android:name="com.fede.launcher.THEME_ICONPACK" />
                <action android:name="com.dlto.atom.launcher.THEME" />
                <action android:name="com.lge.launcher2.THEME" />
                <action android:name="com.sonymobile.home.ICON_PACK" />
                <action android:name="com.tsf.shell.themes" />
                <action android:name="ch.deletescape.lawnchair.ICONPACK" />
                <action android:name="app.lawnchair.icons.THEMED_ICON" />
                <action android:name="com.gridappsinc.launcher.theme.apk_action" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>

            <!-- Manual Single Icon Picker -->
            <intent-filter>
                <action android:name="org.adw.launcher.icons.ACTION_PICK_ICON" />
                <action android:name="com.phonemetra.turbo.launcher.icons.ACTION_PICK_ICON" />
                <action android:name="net.oneplus.launcher.icons.ACTION_PICK_ICON" />
                <action android:name="android.intent.action.PICK" />
                <action android:name="android.intent.action.GET_CONTENT" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
        </activity>

    </application>
</manifest>
"""

# Light mode adaptive colors (used by launchers in Light Theme)
FILES["app/src/main/res/values/colors.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="icon_bg">#FFFFFF</color>
    <color name="icon_fg_primary">#121212</color>
    <color name="icon_fg_accent">#D71921</color>

    <color name="ui_bg">#000000</color>
    <color name="ui_surface">#141414</color>
    <color name="ui_surface_alt">#1B1B1B</color>
    <color name="ui_divider">#1A1A1A</color>
    <color name="ui_red">#D71921</color>
    <color name="ui_text_primary">#FFFFFF</color>
    <color name="ui_text_secondary">#9E9E9E</color>
</resources>
"""

# Dark mode adaptive colors (used in Dark Theme & inside the app preview)
FILES["app/src/main/res/values-night/colors.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="icon_bg">#1B1B1B</color>
    <color name="icon_fg_primary">#FFFFFF</color>
    <color name="icon_fg_accent">#D71921</color>
</resources>
"""

FILES["app/src/main/res/values/strings.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">Nothing</string>
</resources>
"""

FILES["app/src/main/res/values/themes.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.NothingIcons" parent="Theme.MaterialComponents.DayNight.NoActionBar">
        <item name="colorPrimary">@color/ui_red</item>
        <item name="colorPrimaryVariant">@color/ui_red</item>
        <item name="colorOnPrimary">@color/ui_text_primary</item>
        <item name="colorSecondary">@color/ui_red</item>
        <item name="android:windowBackground">@color/ui_bg</item>
        <item name="android:statusBarColor">@color/ui_bg</item>
        <item name="android:navigationBarColor">@color/ui_bg</item>
        <item name="android:windowLightStatusBar">false</item>
    </style>

    <style name="NothingDialog" parent="ThemeOverlay.MaterialComponents.Dialog.Alert">
        <item name="android:windowBackground">@drawable/bg_card_dark</item>
    </style>
</resources>
"""

FILES["app/src/main/res/color/nav_item_color.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:color="#D71921" android:state_checked="true" />
    <item android:color="#D4D4D4" />
</selector>
"""

FILES["app/src/main/res/menu/bottom_nav_menu.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android">
    <item
        android:id="@+id/nav_home"
        android:icon="@drawable/ic_nav_home"
        android:title="Home" />
    <item
        android:id="@+id/nav_icons"
        android:icon="@drawable/ic_nav_icons"
        android:title="Icons" />
    <item
        android:id="@+id/nav_wallpapers"
        android:icon="@drawable/ic_nav_wallpapers"
        android:title="Wallpapers" />
    <item
        android:id="@+id/nav_apply"
        android:icon="@drawable/ic_nav_apply"
        android:title="Apply" />
    <item
        android:id="@+id/nav_request"
        android:icon="@drawable/ic_nav_request"
        android:title="Request" />
</menu>
"""

# UI Vector Drawables
FILES["app/src/main/res/drawable/ic_nav_home.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M3,10.5L12,3l9,7.5V20a1,1 0 0,1 -1,1h-5.5v-6.5h-5V21H4a1,1 0 0,1 -1,-1z"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_nav_icons.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineJoin="round"
        android:pathData="M4,4h6.5v6.5H4zM13.5,4H20v6.5h-6.5zM4,13.5h6.5V20H4zM13.5,13.5H20V20h-6.5z"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_nav_wallpapers.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M3,19L10.5,6l4.2,7.2 2.3,-3.2L21,19z"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_nav_apply.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M12,3l8,4.5v9L12,21l-8,-4.5v-9zM8.5,12.2l2.4,2.4 4.8,-5"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_nav_request.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M14,3H7a2,2 0 0,0 -2,2v14a2,2 0 0,0 2,2h10a2,2 0 0,0 2,-2V8zM14,3v5h5M12,11v6M9,14h6"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_search.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.9"
        android:strokeLineCap="round"
        android:pathData="M11,4a7,7 0 1,0 0,14a7,7 0 1,0 0,-14zM16.2,16.2L20.5,20.5"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_grid_toggle.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.8"
        android:strokeLineJoin="round"
        android:pathData="M4,4h6.5v6.5H4zM13.5,4H20v6.5h-6.5zM4,13.5h6.5V20H4zM13.5,13.5H20V20h-6.5z"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_more_vert.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFF"
        android:pathData="M12,6a1.8,1.8 0 1,0 0,3.6a1.8,1.8 0 1,0 0,-3.6zM12,10.2a1.8,1.8 0 1,0 0,3.6a1.8,1.8 0 1,0 0,-3.6zM12,14.4a1.8,1.8 0 1,0 0,3.6a1.8,1.8 0 1,0 0,-3.6z"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_arrow_back.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M19,12H5M11,6l-6,6 6,6"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_arrow_forward.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="20dp" android:height="20dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.9"
        android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M5,12h14M13,6l6,6 -6,6"/>
</vector>
"""

FILES["app/src/main/res/drawable/ic_close.xml"] = r"""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="22dp" android:height="22dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2"
        android:strokeLineCap="round"
        android:pathData="M6,6l12,12M18,6L6,18"/>
</vector>
"""

FILES["app/src/main/res/drawable/bg_card_dark.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#141414" />
    <corners android:radius="20dp" />
    <stroke android:width="1dp" android:color="#242424" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_button_red.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#D71921" />
    <corners android:radius="14dp" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_button_outline.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#141414" />
    <corners android:radius="14dp" />
    <stroke android:width="1dp" android:color="#333333" />
</shape>
"""

FILES["app/src/main/res/drawable/bg_search_box.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#151515" />
    <corners android:radius="14dp" />
    <stroke android:width="1dp" android:color="#262626" />
</shape>
"""

# Layouts
FILES["app/src/main/res/layout/activity_main.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000"
    android:orientation="vertical">

    <!-- Top App Bar -->
    <LinearLayout
        android:id="@+id/topBar"
        android:layout_width="match_parent"
        android:layout_height="58dp"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="16dp"
        android:paddingEnd="10dp">

        <ImageButton
            android:id="@+id/btnBack"
            android:layout_width="40dp"
            android:layout_height="40dp"
            android:layout_marginEnd="6dp"
            android:background="?attr/selectableItemBackgroundBorderless"
            android:contentDescription="Back"
            android:src="@drawable/ic_arrow_back"
            android:visibility="gone" />

        <TextView
            android:id="@+id/tvTopTitle"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:fontFamily="sans-serif-medium"
            android:text="Icons"
            android:textColor="#FFFFFF"
            android:textSize="22sp" />

        <EditText
            android:id="@+id/etSearch"
            android:layout_width="0dp"
            android:layout_height="40dp"
            android:layout_marginEnd="6dp"
            android:layout_weight="1"
            android:background="@drawable/bg_search_box"
            android:hint="Search icons..."
            android:imeOptions="actionSearch"
            android:inputType="text"
            android:maxLines="1"
            android:paddingStart="14dp"
            android:paddingEnd="14dp"
            android:textColor="#FFFFFF"
            android:textColorHint="#888888"
            android:textSize="14sp"
            android:visibility="gone" />

        <ImageButton
            android:id="@+id/btnSearch"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="?attr/selectableItemBackgroundBorderless"
            android:contentDescription="Search"
            android:src="@drawable/ic_search" />

        <ImageButton
            android:id="@+id/btnGridToggle"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="?attr/selectableItemBackgroundBorderless"
            android:contentDescription="Toggle Layout"
            android:src="@drawable/ic_grid_toggle" />

        <ImageButton
            android:id="@+id/btnMore"
            android:layout_width="42dp"
            android:layout_height="42dp"
            android:background="?attr/selectableItemBackgroundBorderless"
            android:contentDescription="Menu"
            android:src="@drawable/ic_more_vert" />
    </LinearLayout>

    <!-- Main Content Container -->
    <FrameLayout
        android:id="@+id/contentContainer"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1">

        <!-- 1. Home View -->
        <include
            android:id="@+id/viewHome"
            layout="@layout/view_home"
            android:visibility="gone" />

        <!-- 2. Icons View (Sections / Grid) -->
        <androidx.recyclerview.widget.RecyclerView
            android:id="@+id/rvIcons"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:clipToPadding="false"
            android:paddingBottom="16dp" />

        <!-- 3. Wallpapers View -->
        <include
            android:id="@+id/viewWallpapers"
            layout="@layout/view_wallpapers"
            android:visibility="gone" />

        <!-- 4. Apply View -->
        <include
            android:id="@+id/viewApply"
            layout="@layout/view_apply"
            android:visibility="gone" />

        <!-- 5. Request View -->
        <include
            android:id="@+id/viewRequest"
            layout="@layout/view_request"
            android:visibility="gone" />

        <ProgressBar
            android:id="@+id/progressCenter"
            android:layout_width="40dp"
            android:layout_height="40dp"
            android:layout_gravity="center"
            android:indeterminateTint="#D71921"
            android:visibility="gone" />
    </FrameLayout>

    <View
        android:layout_width="match_parent"
        android:layout_height="1dp"
        android:background="#141414" />

    <!-- Bottom 5-Tab Navigation -->
    <com.google.android.material.bottomnavigation.BottomNavigationView
        android:id="@+id/bottomNav"
        android:layout_width="match_parent"
        android:layout_height="68dp"
        android:background="#000000"
        app:itemActiveIndicatorStyle="@null"
        app:itemIconSize="22dp"
        app:itemIconTint="@color/nav_item_color"
        app:itemTextColor="@color/nav_item_color"
        app:labelVisibilityMode="labeled"
        app:menu="@menu/bottom_nav_menu" />

</LinearLayout>
"""

FILES["app/src/main/res/layout/item_category_section.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingTop="14dp">

    <LinearLayout
        android:id="@+id/sectionHeader"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="?attr/selectableItemBackground"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="18dp"
        android:paddingTop="6dp"
        android:paddingEnd="18dp"
        android:paddingBottom="12dp">

        <TextView
            android:id="@+id/tvCategoryTitle"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:fontFamily="sans-serif-medium"
            android:text="Latest"
            android:textColor="#D71921"
            android:textSize="14sp" />

        <TextView
            android:id="@+id/tvCategoryCount"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginEnd="10dp"
            android:text="160 Icons"
            android:textColor="#E5E5E5"
            android:textSize="13sp" />

        <ImageView
            android:layout_width="18dp"
            android:layout_height="18dp"
            android:src="@drawable/ic_arrow_forward" />
    </LinearLayout>

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:paddingStart="12dp"
        android:paddingEnd="12dp"
        android:paddingBottom="20dp">

        <FrameLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:padding="6dp">
            <androidx.cardview.widget.CardView
                android:id="@+id/card0"
                android:layout_width="match_parent"
                android:layout_height="72dp"
                app:cardBackgroundColor="#1B1B1B"
                app:cardCornerRadius="18dp"
                app:cardElevation="0dp">
                <ImageView
                    android:id="@+id/img0"
                    android:layout_width="match_parent"
                    android:layout_height="match_parent"
                    android:scaleType="centerCrop"
                    android:scaleX="1.48"
                    android:scaleY="1.48" />
            </androidx.cardview.widget.CardView>
        </FrameLayout>

        <FrameLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:padding="6dp">
            <androidx.cardview.widget.CardView
                android:id="@+id/card1"
                android:layout_width="match_parent"
                android:layout_height="72dp"
                app:cardBackgroundColor="#1B1B1B"
                app:cardCornerRadius="18dp"
                app:cardElevation="0dp">
                <ImageView
                    android:id="@+id/img1"
                    android:layout_width="match_parent"
                    android:layout_height="match_parent"
                    android:scaleType="centerCrop"
                    android:scaleX="1.48"
                    android:scaleY="1.48" />
            </androidx.cardview.widget.CardView>
        </FrameLayout>

        <FrameLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:padding="6dp">
            <androidx.cardview.widget.CardView
                android:id="@+id/card2"
                android:layout_width="match_parent"
                android:layout_height="72dp"
                app:cardBackgroundColor="#1B1B1B"
                app:cardCornerRadius="18dp"
                app:cardElevation="0dp">
                <ImageView
                    android:id="@+id/img2"
                    android:layout_width="match_parent"
                    android:layout_height="match_parent"
                    android:scaleType="centerCrop"
                    android:scaleX="1.48"
                    android:scaleY="1.48" />
            </androidx.cardview.widget.CardView>
        </FrameLayout>

        <FrameLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:padding="6dp">
            <androidx.cardview.widget.CardView
                android:id="@+id/card3"
                android:layout_width="match_parent"
                android:layout_height="72dp"
                app:cardBackgroundColor="#1B1B1B"
                app:cardCornerRadius="18dp"
                app:cardElevation="0dp">
                <ImageView
                    android:id="@+id/img3"
                    android:layout_width="match_parent"
                    android:layout_height="match_parent"
                    android:scaleType="centerCrop"
                    android:scaleX="1.48"
                    android:scaleY="1.48" />
            </androidx.cardview.widget.CardView>
        </FrameLayout>
    </LinearLayout>

    <View
        android:layout_width="match_parent"
        android:layout_height="1dp"
        android:background="#1A1A1A" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/item_icon_grid.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:padding="8dp">

    <androidx.cardview.widget.CardView
        android:id="@+id/cardIcon"
        android:layout_width="match_parent"
        android:layout_height="74dp"
        app:cardBackgroundColor="#1B1B1B"
        app:cardCornerRadius="18dp"
        app:cardElevation="0dp">

        <ImageView
            android:id="@+id/imgIcon"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:scaleType="centerCrop"
            android:scaleX="1.48"
            android:scaleY="1.48" />
    </androidx.cardview.widget.CardView>
</FrameLayout>
"""

FILES["app/src/main/res/layout/view_home.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:padding="18dp">

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="@drawable/bg_card_dark"
            android:orientation="vertical"
            android:padding="22dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:fontFamily="monospace"
                android:letterSpacing="0.16"
                android:text="NOTHING // ADAPTIVE"
                android:textColor="#D71921"
                android:textSize="12sp"
                android:textStyle="bold" />

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:fontFamily="sans-serif-medium"
                android:text="Nothing Icon Pack"
                android:textColor="#FFFFFF"
                android:textSize="26sp" />

            <TextView
                android:id="@+id/tvHomeSubtitle"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:lineSpacingMultiplier="1.25"
                android:text="Adaptive Dual-Tone icons designed for Smart Launcher 6. Automatically switches between Dark AMOLED and Crisp Light modes."
                android:textColor="#A8A8A8"
                android:textSize="13.5sp" />

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="18dp"
                android:orientation="horizontal">

                <LinearLayout
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:orientation="vertical">
                    <TextView
                        android:id="@+id/tvStatIcons"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:fontFamily="monospace"
                        android:text="0"
                        android:textColor="#FFFFFF"
                        android:textSize="24sp"
                        android:textStyle="bold" />
                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:text="Adaptive Icons"
                        android:textColor="#8E8E8E"
                        android:textSize="12sp" />
                </LinearLayout>

                <LinearLayout
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:orientation="vertical">
                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:fontFamily="monospace"
                        android:text="50"
                        android:textColor="#D71921"
                        android:textSize="24sp"
                        android:textStyle="bold" />
                    <TextView
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:text="AMOLED Walls"
                        android:textColor="#8E8E8E"
                        android:textSize="12sp" />
                </LinearLayout>
            </LinearLayout>

            <TextView
                android:id="@+id/btnQuickApply"
                android:layout_width="match_parent"
                android:layout_height="48dp"
                android:layout_marginTop="20dp"
                android:background="@drawable/bg_button_red"
                android:fontFamily="sans-serif-medium"
                android:gravity="center"
                android:text="Apply on Smart Launcher 6"
                android:textColor="#FFFFFF"
                android:textSize="14.5sp" />
        </LinearLayout>

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="16dp"
            android:background="@drawable/bg_card_dark"
            android:orientation="vertical"
            android:padding="20dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:fontFamily="sans-serif-medium"
                android:text="Adaptive Dark &amp; Light Preview"
                android:textColor="#FFFFFF"
                android:textSize="16sp" />

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:text="Every icon adapts automatically to your launcher theme &amp; icon shape, with built-in Icon Masking for unthemed apps."
                android:textColor="#9E9E9E"
                android:textSize="13sp" />

            <TextView
                android:id="@+id/btnTogglePreviewMode"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_marginTop="14dp"
                android:background="@drawable/bg_button_outline"
                android:gravity="center"
                android:text="Switch Icons Tab to Light Preview"
                android:textColor="#FFFFFF"
                android:textSize="13.5sp" />
        </LinearLayout>

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="16dp"
            android:background="@drawable/bg_card_dark"
            android:orientation="vertical"
            android:padding="20dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:fontFamily="sans-serif-medium"
                android:text="Quick Actions"
                android:textColor="#FFFFFF"
                android:textSize="16sp" />

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="14dp"
                android:orientation="horizontal">

                <TextView
                    android:id="@+id/btnHomeBrowseIcons"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_marginEnd="6dp"
                    android:layout_weight="1"
                    android:background="@drawable/bg_button_outline"
                    android:gravity="center"
                    android:text="Browse Icons"
                    android:textColor="#FFFFFF"
                    android:textSize="13sp" />

                <TextView
                    android:id="@+id/btnHomeWallpapers"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_marginStart="6dp"
                    android:layout_weight="1"
                    android:background="@drawable/bg_button_outline"
                    android:gravity="center"
                    android:text="50 Wallpapers"
                    android:textColor="#FFFFFF"
                    android:textSize="13sp" />
            </LinearLayout>
        </LinearLayout>

    </LinearLayout>
</ScrollView>
"""

FILES["app/src/main/res/layout/view_wallpapers.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000"
    android:orientation="vertical">

    <HorizontalScrollView
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:scrollbars="none"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingBottom="10dp">

        <LinearLayout
            android:id="@+id/wallCategoryChips"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:orientation="horizontal" />
    </HorizontalScrollView>

    <FrameLayout
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1">

        <androidx.recyclerview.widget.RecyclerView
            android:id="@+id/rvWallpapers"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:clipToPadding="false"
            android:paddingStart="10dp"
            android:paddingEnd="10dp"
            android:paddingBottom="16dp" />

        <LinearLayout
            android:id="@+id/wallErrorBox"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_gravity="center"
            android:gravity="center"
            android:orientation="vertical"
            android:visibility="gone">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="Could not load wallpapers"
                android:textColor="#AAAAAA"
                android:textSize="14sp" />

            <TextView
                android:id="@+id/btnRetryWalls"
                android:layout_width="130dp"
                android:layout_height="40dp"
                android:layout_marginTop="12dp"
                android:background="@drawable/bg_button_red"
                android:gravity="center"
                android:text="Retry"
                android:textColor="#FFFFFF" />
        </LinearLayout>
    </FrameLayout>
</LinearLayout>
"""

FILES["app/src/main/res/layout/item_wallpaper.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:padding="6dp">

    <androidx.cardview.widget.CardView
        android:layout_width="match_parent"
        android:layout_height="265dp"
        app:cardBackgroundColor="#121212"
        app:cardCornerRadius="18dp"
        app:cardElevation="0dp">

        <ImageView
            android:id="@+id/imgWallpaper"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:scaleType="centerCrop" />

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_gravity="bottom"
            android:background="#B3000000"
            android:orientation="vertical"
            android:padding="10dp">

            <TextView
                android:id="@+id/tvWallName"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:ellipsize="end"
                android:maxLines="1"
                android:textColor="#FFFFFF"
                android:textSize="13sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/tvWallCategory"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:textColor="#D71921"
                android:textSize="11sp" />
        </LinearLayout>
    </androidx.cardview.widget.CardView>
</FrameLayout>
"""

FILES["app/src/main/res/layout/view_apply.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000"
    android:orientation="vertical">

    <TextView
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:paddingStart="18dp"
        android:paddingTop="4dp"
        android:paddingEnd="18dp"
        android:paddingBottom="10dp"
        android:text="Tap your launcher below to apply Nothing Adaptive Icons immediately."
        android:textColor="#9E9E9E"
        android:textSize="13sp" />

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/rvLaunchers"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:clipToPadding="false"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingBottom="16dp" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/item_launcher.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginBottom="10dp"
    android:background="@drawable/bg_card_dark"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:padding="16dp">

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical">

        <TextView
            android:id="@+id/tvLauncherName"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:fontFamily="sans-serif-medium"
            android:textColor="#FFFFFF"
            android:textSize="15.5sp" />

        <TextView
            android:id="@+id/tvLauncherStatus"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:textColor="#9E9E9E"
            android:textSize="12sp" />
    </LinearLayout>

    <TextView
        android:id="@+id/btnLauncherAction"
        android:layout_width="wrap_content"
        android:layout_height="36dp"
        android:background="@drawable/bg_button_red"
        android:gravity="center"
        android:paddingStart="16dp"
        android:paddingEnd="16dp"
        android:text="Apply"
        android:textColor="#FFFFFF"
        android:textSize="13sp" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/view_request.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000"
    android:orientation="vertical">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="18dp"
        android:paddingEnd="18dp"
        android:paddingBottom="10dp">

        <TextView
            android:id="@+id/tvRequestSummary"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:text="Scanning unthemed apps..."
            android:textColor="#9E9E9E"
            android:textSize="13sp" />

        <TextView
            android:id="@+id/btnSelectAllReq"
            android:layout_width="wrap_content"
            android:layout_height="32dp"
            android:background="@drawable/bg_button_outline"
            android:gravity="center"
            android:paddingStart="12dp"
            android:paddingEnd="12dp"
            android:text="Select All"
            android:textColor="#FFFFFF"
            android:textSize="12sp" />
    </LinearLayout>

    <androidx.recyclerview.widget.RecyclerView
        android:id="@+id/rvRequestApps"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:clipToPadding="false"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingBottom="10dp" />

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="#0A0A0A"
        android:orientation="horizontal"
        android:padding="12dp">

        <TextView
            android:id="@+id/btnCopyRequest"
            android:layout_width="0dp"
            android:layout_height="44dp"
            android:layout_marginEnd="6dp"
            android:layout_weight="1"
            android:background="@drawable/bg_button_outline"
            android:gravity="center"
            android:text="Copy List"
            android:textColor="#FFFFFF"
            android:textSize="13.5sp" />

        <TextView
            android:id="@+id/btnShareRequest"
            android:layout_width="0dp"
            android:layout_height="44dp"
            android:layout_marginStart="6dp"
            android:layout_weight="1"
            android:background="@drawable/bg_button_red"
            android:gravity="center"
            android:text="Share Request"
            android:textColor="#FFFFFF"
            android:textSize="13.5sp" />
    </LinearLayout>
</LinearLayout>
"""

FILES["app/src/main/res/layout/item_request_app.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginBottom="8dp"
    android:background="@drawable/bg_card_dark"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:padding="12dp">

    <ImageView
        android:id="@+id/imgAppIcon"
        android:layout_width="42dp"
        android:layout_height="42dp" />

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_marginStart="12dp"
        android:layout_weight="1"
        android:orientation="vertical">

        <TextView
            android:id="@+id/tvAppName"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:textColor="#FFFFFF"
            android:textSize="14.5sp" />

        <TextView
            android:id="@+id/tvAppPkg"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:textColor="#888888"
            android:textSize="11.5sp" />
    </LinearLayout>

    <CheckBox
        android:id="@+id/cbAppSelect"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:buttonTint="#D71921" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/dialog_icon_preview.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:background="@drawable/bg_card_dark"
    android:gravity="center_horizontal"
    android:orientation="vertical"
    android:padding="24dp">

    <LinearLayout
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:orientation="horizontal">

        <androidx.cardview.widget.CardView
            android:layout_width="96dp"
            android:layout_height="96dp"
            android:layout_marginEnd="14dp"
            app:cardBackgroundColor="#1B1B1B"
            app:cardCornerRadius="24dp"
            app:cardElevation="0dp">
            <ImageView
                android:id="@+id/imgPreviewDark"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:scaleType="centerCrop"
                android:scaleX="1.48"
                android:scaleY="1.48" />
        </androidx.cardview.widget.CardView>

        <androidx.cardview.widget.CardView
            android:layout_width="96dp"
            android:layout_height="96dp"
            app:cardBackgroundColor="#FFFFFF"
            app:cardCornerRadius="24dp"
            app:cardElevation="0dp">
            <ImageView
                android:id="@+id/imgPreviewLight"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:scaleType="centerCrop"
                android:scaleX="1.48"
                android:scaleY="1.48" />
        </androidx.cardview.widget.CardView>
    </LinearLayout>

    <TextView
        android:id="@+id/tvPreviewLabel"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:fontFamily="sans-serif-medium"
        android:textColor="#FFFFFF"
        android:textSize="18sp" />

    <TextView
        android:id="@+id/tvPreviewDrawable"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:fontFamily="monospace"
        android:textColor="#D71921"
        android:textSize="12sp" />

    <TextView
        android:id="@+id/btnClosePreview"
        android:layout_width="match_parent"
        android:layout_height="42dp"
        android:layout_marginTop="18dp"
        android:background="@drawable/bg_button_red"
        android:gravity="center"
        android:text="Close"
        android:textColor="#FFFFFF"
        android:textSize="14sp" />
</LinearLayout>
"""

FILES["app/src/main/res/layout/dialog_wallpaper_preview.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#000000">

    <ImageView
        android:id="@+id/imgWallFull"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:scaleType="centerCrop" />

    <ProgressBar
        android:id="@+id/pbWallLoading"
        android:layout_width="42dp"
        android:layout_height="42dp"
        android:layout_gravity="center"
        android:indeterminateTint="#D71921" />

    <ImageButton
        android:id="@+id/btnCloseWall"
        android:layout_width="44dp"
        android:layout_height="44dp"
        android:layout_gravity="top|end"
        android:layout_margin="18dp"
        android:background="@drawable/bg_card_dark"
        android:src="@drawable/ic_close" />

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom"
        android:background="#CC000000"
        android:orientation="vertical"
        android:padding="18dp">

        <TextView
            android:id="@+id/tvWallPreviewTitle"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:fontFamily="sans-serif-medium"
            android:textColor="#FFFFFF"
            android:textSize="18sp" />

        <TextView
            android:id="@+id/tvWallPreviewCat"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textColor="#D71921"
            android:textSize="12.5sp" />

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="14dp"
            android:orientation="horizontal">

            <TextView
                android:id="@+id/btnSetHome"
                android:layout_width="0dp"
                android:layout_height="44dp"
                android:layout_marginEnd="5dp"
                android:layout_weight="1"
                android:background="@drawable/bg_button_outline"
                android:gravity="center"
                android:text="Home"
                android:textColor="#FFFFFF"
                android:textSize="13sp" />

            <TextView
                android:id="@+id/btnSetLock"
                android:layout_width="0dp"
                android:layout_height="44dp"
                android:layout_marginStart="5dp"
                android:layout_marginEnd="5dp"
                android:layout_weight="1"
                android:background="@drawable/bg_button_outline"
                android:gravity="center"
                android:text="Lock"
                android:textColor="#FFFFFF"
                android:textSize="13sp" />

            <TextView
                android:id="@+id/btnSetBoth"
                android:layout_width="0dp"
                android:layout_height="44dp"
                android:layout_marginStart="5dp"
                android:layout_weight="1"
                android:background="@drawable/bg_button_red"
                android:gravity="center"
                android:text="Set Both"
                android:textColor="#FFFFFF"
                android:textSize="13sp" />
        </LinearLayout>
    </LinearLayout>
</FrameLayout>
"""

# Kotlin Source Files
FILES["app/src/main/java/com/nothing/adaptive/icons/Models.kt"] = r"""package com.nothing.adaptive.icons

import android.graphics.drawable.Drawable

data class IconItem(
    val drawable: String,
    val label: String
)

data class IconCategory(
    val id: String,
    val title: String,
    val icons: List<IconItem>
)

data class WallpaperItem(
    val id: String,
    val name: String,
    val category: String,
    val url: String,
    val thumb: String
)

data class LauncherInfo(
    val name: String,
    val packages: List<String>,
    val note: String,
    val isInstalled: Boolean = false,
    val installedPackage: String? = null
)

data class UnthemedApp(
    val name: String,
    val packageName: String,
    val activityName: String,
    val icon: Drawable?,
    var selected: Boolean = false
)
"""

FILES["app/src/main/java/com/nothing/adaptive/icons/Adapters.kt"] = r"""package com.nothing.adaptive.icons

import android.content.Context
import android.content.res.Configuration
import android.graphics.Color
import android.graphics.drawable.Drawable
import android.util.LruCache
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.CheckBox
import android.widget.ImageView
import android.widget.TextView
import androidx.cardview.widget.CardView
import androidx.core.content.res.ResourcesCompat
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.bumptech.glide.load.resource.drawable.DrawableTransitionOptions

class IconLoader(private val context: Context) {
    private val resIdCache = HashMap<String, Int>(4096)
    private val drawableCache = LruCache<String, Drawable>(420)

    private val darkContext: Context by lazy {
        val cfg = Configuration(context.resources.configuration)
        cfg.uiMode = (cfg.uiMode and Configuration.UI_MODE_NIGHT_MASK.inv()) or Configuration.UI_MODE_NIGHT_YES
        context.createConfigurationContext(cfg)
    }

    private val lightContext: Context by lazy {
        val cfg = Configuration(context.resources.configuration)
        cfg.uiMode = (cfg.uiMode and Configuration.UI_MODE_NIGHT_MASK.inv()) or Configuration.UI_MODE_NIGHT_NO
        context.createConfigurationContext(cfg)
    }

    fun load(name: String, lightMode: Boolean): Drawable? {
        val cacheKey = (if (lightMode) "L:" else "D:") + name
        drawableCache.get(cacheKey)?.let { return it }
        val resId = resIdCache.getOrPut(name) {
            context.resources.getIdentifier(name, "drawable", context.packageName)
        }
        if (resId == 0) return null
        return try {
            val targetCtx = if (lightMode) lightContext else darkContext
            val d = ResourcesCompat.getDrawable(targetCtx.resources, resId, targetCtx.theme)
            if (d != null) drawableCache.put(cacheKey, d)
            d
        } catch (_: Exception) {
            null
        }
    }
}

class CategorySectionsAdapter(
    private var categories: List<IconCategory>,
    private val loader: IconLoader,
    var lightPreview: Boolean,
    private val onCategoryClick: (IconCategory) -> Unit,
    private val onIconClick: (IconItem) -> Unit
) : RecyclerView.Adapter<CategorySectionsAdapter.VH>() {

    fun update(newCategories: List<IconCategory>, light: Boolean) {
        categories = newCategories
        lightPreview = light
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_category_section, parent, false)
        return VH(v)
    }

    override fun getItemCount() = categories.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val cat = categories[position]
        holder.title.text = cat.title
        holder.count.text = "${cat.icons.size} Icons"
        holder.header.setOnClickListener { onCategoryClick(cat) }

        val tileColor = if (lightPreview) Color.WHITE else Color.parseColor("#1B1B1B")
        val previews = cat.icons.take(4)

        for (i in 0 until 4) {
            val card = holder.cards[i]
            val img = holder.imgs[i]
            if (i < previews.size) {
                val item = previews[i]
                card.visibility = View.VISIBLE
                card.setCardBackgroundColor(tileColor)
                img.setImageDrawable(loader.load(item.drawable, lightPreview))
                card.setOnClickListener { onIconClick(item) }
            } else {
                card.visibility = View.INVISIBLE
                card.setOnClickListener(null)
            }
        }
    }

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val header: View = v.findViewById(R.id.sectionHeader)
        val title: TextView = v.findViewById(R.id.tvCategoryTitle)
        val count: TextView = v.findViewById(R.id.tvCategoryCount)
        val cards = listOf<CardView>(
            v.findViewById(R.id.card0),
            v.findViewById(R.id.card1),
            v.findViewById(R.id.card2),
            v.findViewById(R.id.card3)
        )
        val imgs = listOf<ImageView>(
            v.findViewById(R.id.img0),
            v.findViewById(R.id.img1),
            v.findViewById(R.id.img2),
            v.findViewById(R.id.img3)
        )
    }
}

class IconGridAdapter(
    private var items: List<IconItem>,
    private val loader: IconLoader,
    var lightPreview: Boolean,
    private val onIconClick: (IconItem) -> Unit
) : RecyclerView.Adapter<IconGridAdapter.VH>() {

    fun update(newItems: List<IconItem>, light: Boolean) {
        items = newItems
        lightPreview = light
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_icon_grid, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val item = items[position]
        holder.card.setCardBackgroundColor(
            if (lightPreview) Color.WHITE else Color.parseColor("#1B1B1B")
        )
        holder.img.setImageDrawable(loader.load(item.drawable, lightPreview))
        holder.card.setOnClickListener { onIconClick(item) }
    }

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val card: CardView = v.findViewById(R.id.cardIcon)
        val img: ImageView = v.findViewById(R.id.imgIcon)
    }
}

class WallpaperAdapter(
    private var items: List<WallpaperItem>,
    private val onClick: (WallpaperItem) -> Unit
) : RecyclerView.Adapter<WallpaperAdapter.VH>() {

    fun update(newItems: List<WallpaperItem>) {
        items = newItems
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_wallpaper, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val item = items[position]
        holder.name.text = item.name
        holder.cat.text = item.category
        Glide.with(holder.img)
            .load(item.thumb)
            .transition(DrawableTransitionOptions.withCrossFade())
            .into(holder.img)
        holder.itemView.setOnClickListener { onClick(item) }
    }

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val img: ImageView = v.findViewById(R.id.imgWallpaper)
        val name: TextView = v.findViewById(R.id.tvWallName)
        val cat: TextView = v.findViewById(R.id.tvWallCategory)
    }
}

class LauncherAdapter(
    private var items: List<LauncherInfo>,
    private val onClick: (LauncherInfo) -> Unit
) : RecyclerView.Adapter<LauncherAdapter.VH>() {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_launcher, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val item = items[position]
        holder.name.text = item.name
        holder.status.text = if (item.isInstalled) "Installed • ${item.note}" else "Not installed"
        holder.status.setTextColor(
            if (item.isInstalled) Color.parseColor("#E0E0E0") else Color.parseColor("#777777")
        )
        holder.btn.text = if (item.isInstalled) "Apply" else "Open"
        holder.btn.setBackgroundResource(
            if (item.isInstalled) R.drawable.bg_button_red else R.drawable.bg_button_outline
        )
        holder.itemView.setOnClickListener { onClick(item) }
        holder.btn.setOnClickListener { onClick(item) }
    }

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val name: TextView = v.findViewById(R.id.tvLauncherName)
        val status: TextView = v.findViewById(R.id.tvLauncherStatus)
        val btn: TextView = v.findViewById(R.id.btnLauncherAction)
    }
}

class RequestAppsAdapter(
    private var items: List<UnthemedApp>,
    private val onSelectionChanged: () -> Unit
) : RecyclerView.Adapter<RequestAppsAdapter.VH>() {

    fun update(newItems: List<UnthemedApp>) {
        items = newItems
        notifyDataSetChanged()
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_request_app, parent, false)
        return VH(v)
    }

    override fun getItemCount() = items.size

    override fun onBindViewHolder(holder: VH, position: Int) {
        val app = items[position]
        holder.name.text = app.name
        holder.pkg.text = app.packageName
        holder.icon.setImageDrawable(app.icon)
        holder.cb.setOnCheckedChangeListener(null)
        holder.cb.isChecked = app.selected
        holder.cb.setOnCheckedChangeListener { _, checked ->
            app.selected = checked
            onSelectionChanged()
        }
        holder.itemView.setOnClickListener {
            app.selected = !app.selected
            holder.cb.isChecked = app.selected
            onSelectionChanged()
        }
    }

    class VH(v: View) : RecyclerView.ViewHolder(v) {
        val icon: ImageView = v.findViewById(R.id.imgAppIcon)
        val name: TextView = v.findViewById(R.id.tvAppName)
        val pkg: TextView = v.findViewById(R.id.tvAppPkg)
        val cb: CheckBox = v.findViewById(R.id.cbAppSelect)
    }
}
"""

MAIN_ACTIVITY_KT = r"""package com.nothing.adaptive.icons

import android.app.Activity
import android.app.Dialog
import android.app.WallpaperManager
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.view.ViewGroup
import android.view.Window
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.ImageButton
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.PopupMenu
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import androidx.recyclerview.widget.GridLayoutManager
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.google.android.material.bottomnavigation.BottomNavigationView
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.URL

class MainActivity : AppCompatActivity() {

    companion object {
        private const val WALLPAPERS_JSON_URL = "__WALLPAPERS_URL__"
        private val PICK_ACTIONS = setOf(
            "org.adw.launcher.icons.ACTION_PICK_ICON",
            "com.phonemetra.turbo.launcher.icons.ACTION_PICK_ICON",
            "net.oneplus.launcher.icons.ACTION_PICK_ICON",
            Intent.ACTION_PICK,
            Intent.ACTION_GET_CONTENT
        )
    }

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    private lateinit var iconLoader: IconLoader
    private lateinit var rvIcons: RecyclerView
    private lateinit var rvWallpapers: RecyclerView
    private lateinit var rvLaunchers: RecyclerView
    private lateinit var rvRequestApps: RecyclerView

    private lateinit var viewHome: View
    private lateinit var viewWallpapers: View
    private lateinit var viewApply: View
    private lateinit var viewRequest: View
    private lateinit var progressCenter: ProgressBar

    private lateinit var btnBack: ImageButton
    private lateinit var tvTopTitle: TextView
    private lateinit var etSearch: EditText
    private lateinit var btnSearch: ImageButton
    private lateinit var btnGridToggle: ImageButton
    private lateinit var btnMore: ImageButton
    private lateinit var bottomNav: BottomNavigationView

    private var categories: List<IconCategory> = emptyList()
    private var allUniqueIcons: List<IconItem> = emptyList()
    private var totalIconsCount = 0

    private var activeTabId = R.id.nav_icons
    private var activeCategory: IconCategory? = null
    private var isAllGridMode = false
    private var isSearchOpen = false
    private var lightPreviewMode = false
    private var isPickerMode = false

    private var sectionsAdapter: CategorySectionsAdapter? = null
    private var gridAdapter: IconGridAdapter? = null

    private var allWallpapers: List<WallpaperItem> = emptyList()
    private var wallsLoaded = false
    private var activeWallCategory = "All"
    private lateinit var wallAdapter: WallpaperAdapter

    private var unthemedApps: List<UnthemedApp> = emptyList()
    private var requestLoaded = false
    private lateinit var reqAdapter: RequestAppsAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        AppCompatDelegate.setDefaultNightMode(AppCompatDelegate.MODE_NIGHT_YES)
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        isPickerMode = intent?.action in PICK_ACTIONS
        iconLoader = IconLoader(this)

        bindViews()
        setupNavigation()
        setupTopBarActions()
        setupHomeActions()
        setupWallpapersSection()
        setupApplySection()
        setupRequestSection()
        setupBackHandler()

        loadCatalogAsync()
    }

    override fun onDestroy() {
        super.onDestroy()
        scope.cancel()
    }

    private fun bindViews() {
        rvIcons = findViewById(R.id.rvIcons)
        viewHome = findViewById(R.id.viewHome)
        viewWallpapers = findViewById(R.id.viewWallpapers)
        viewApply = findViewById(R.id.viewApply)
        viewRequest = findViewById(R.id.viewRequest)
        progressCenter = findViewById(R.id.progressCenter)

        btnBack = findViewById(R.id.btnBack)
        tvTopTitle = findViewById(R.id.tvTopTitle)
        etSearch = findViewById(R.id.etSearch)
        btnSearch = findViewById(R.id.btnSearch)
        btnGridToggle = findViewById(R.id.btnGridToggle)
        btnMore = findViewById(R.id.btnMore)
        bottomNav = findViewById(R.id.bottomNav)
    }

    private fun setupNavigation() {
        bottomNav.selectedItemId = R.id.nav_icons
        bottomNav.setOnItemSelectedListener { item ->
            if (isSearchOpen) closeSearch()
            activeTabId = item.itemId
            if (activeTabId != R.id.nav_icons) {
                activeCategory = null
            }
            refreshTabVisibility()
            true
        }
    }

    private fun setupTopBarActions() {
        btnBack.setOnClickListener {
            if (isSearchOpen) {
                closeSearch()
            } else if (activeCategory != null) {
                activeCategory = null
                renderIconsView()
            }
        }

        btnSearch.setOnClickListener {
            if (!isSearchOpen) {
                openSearch()
            } else {
                closeSearch()
            }
        }

        etSearch.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                if (activeTabId == R.id.nav_icons) {
                    applyIconSearch(s?.toString().orEmpty())
                }
            }
            override fun afterTextChanged(s: Editable?) {}
        })

        btnGridToggle.setOnClickListener {
            if (activeTabId == R.id.nav_icons) {
                activeCategory = null
                isAllGridMode = !isAllGridMode
                renderIconsView()
            }
        }

        btnMore.setOnClickListener { anchor ->
            val popup = PopupMenu(this, anchor)
            popup.menu.add(
                0, 1, 0,
                if (lightPreviewMode) "Preview Dark Adaptive Icons" else "Preview Light Adaptive Icons"
            )
            popup.menu.add(0, 2, 1, "Apply on Smart Launcher 6")
            popup.setOnMenuItemClickListener { m ->
                when (m.itemId) {
                    1 -> {
                        lightPreviewMode = !lightPreviewMode
                        updatePreviewToggleText()
                        renderIconsView()
                        true
                    }
                    2 -> {
                        applyToSmartLauncher()
                        true
                    }
                    else -> false
                }
            }
            popup.show()
        }
    }

    private fun openSearch() {
        isSearchOpen = true
        tvTopTitle.visibility = View.GONE
        etSearch.visibility = View.VISIBLE
        btnBack.visibility = View.VISIBLE
        btnGridToggle.visibility = View.GONE
        btnMore.visibility = View.GONE
        btnSearch.setImageResource(R.drawable.ic_close)
        etSearch.requestFocus()
        val imm = getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager
        imm.showSoftInput(etSearch, InputMethodManager.SHOW_IMPLICIT)
        applyIconSearch(etSearch.text?.toString().orEmpty())
    }

    private fun closeSearch() {
        isSearchOpen = false
        etSearch.setText("")
        etSearch.visibility = View.GONE
        tvTopTitle.visibility = View.VISIBLE
        btnSearch.setImageResource(R.drawable.ic_search)
        val imm = getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager
        imm.hideSoftInputFromWindow(etSearch.windowToken, 0)
        renderIconsView()
    }

    private fun setupBackHandler() {
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                when {
                    isSearchOpen -> closeSearch()
                    activeTabId == R.id.nav_icons && activeCategory != null -> {
                        activeCategory = null
                        renderIconsView()
                    }
                    activeTabId != R.id.nav_icons -> {
                        bottomNav.selectedItemId = R.id.nav_icons
                    }
                    else -> {
                        isEnabled = false
                        onBackPressedDispatcher.onBackPressed()
                    }
                }
            }
        })
    }

    private fun refreshTabVisibility() {
        viewHome.visibility = if (activeTabId == R.id.nav_home) View.VISIBLE else View.GONE
        rvIcons.visibility = if (activeTabId == R.id.nav_icons) View.VISIBLE else View.GONE
        viewWallpapers.visibility = if (activeTabId == R.id.nav_wallpapers) View.VISIBLE else View.GONE
        viewApply.visibility = if (activeTabId == R.id.nav_apply) View.VISIBLE else View.GONE
        viewRequest.visibility = if (activeTabId == R.id.nav_request) View.VISIBLE else View.GONE

        when (activeTabId) {
            R.id.nav_home -> {
                tvTopTitle.text = "Nothing"
                btnBack.visibility = View.GONE
                btnSearch.visibility = View.GONE
                btnGridToggle.visibility = View.GONE
                btnMore.visibility = View.VISIBLE
            }
            R.id.nav_icons -> {
                renderIconsView()
            }
            R.id.nav_wallpapers -> {
                tvTopTitle.text = "Wallpapers"
                btnBack.visibility = View.GONE
                btnSearch.visibility = View.GONE
                btnGridToggle.visibility = View.GONE
                btnMore.visibility = View.GONE
                if (!wallsLoaded) loadWallpapersAsync()
            }
            R.id.nav_apply -> {
                tvTopTitle.text = "Apply"
                btnBack.visibility = View.GONE
                btnSearch.visibility = View.GONE
                btnGridToggle.visibility = View.GONE
                btnMore.visibility = View.GONE
            }
            R.id.nav_request -> {
                tvTopTitle.text = "Request"
                btnBack.visibility = View.GONE
                btnSearch.visibility = View.GONE
                btnGridToggle.visibility = View.GONE
                btnMore.visibility = View.GONE
                if (!requestLoaded) scanUnthemedAppsAsync()
            }
        }
    }

    private fun loadCatalogAsync() {
        progressCenter.visibility = View.VISIBLE
        scope.launch {
            val loaded = withContext(Dispatchers.IO) {
                val raw = assets.open("icons_catalog.json").bufferedReader().use { it.readText() }
                val root = JSONObject(raw)
                val total = root.optInt("total", 0)
                val catsArr = root.getJSONArray("categories")
                val catList = ArrayList<IconCategory>()
                val uniqueMap = LinkedHashMap<String, IconItem>()

                for (i in 0 until catsArr.length()) {
                    val obj = catsArr.getJSONObject(i)
                    val cid = obj.getString("id")
                    val title = obj.getString("title")
                    val iconsArr = obj.getJSONArray("icons")
                    val list = ArrayList<IconItem>(iconsArr.length())
                    for (j in 0 until iconsArr.length()) {
                        val ic = iconsArr.getJSONObject(j)
                        val item = IconItem(ic.getString("drawable"), ic.getString("label"))
                        list.add(item)
                        if (cid != "latest") uniqueMap[item.drawable] = item
                    }
                    catList.add(IconCategory(cid, title, list))
                }
                Triple(total, catList, uniqueMap.values.toList())
            }

            totalIconsCount = loaded.first
            categories = loaded.second
            allUniqueIcons = loaded.third
            progressCenter.visibility = View.GONE

            findViewById<TextView>(R.id.tvStatIcons).text = "$totalIconsCount+"
            refreshTabVisibility()
        }
    }

    private fun renderIconsView() {
        if (activeTabId != R.id.nav_icons) return

        val cat = activeCategory
        if (isSearchOpen) {
            applyIconSearch(etSearch.text?.toString().orEmpty())
            return
        }

        if (cat != null) {
            tvTopTitle.text = cat.title
            btnBack.visibility = View.VISIBLE
            btnSearch.visibility = View.VISIBLE
            btnGridToggle.visibility = View.GONE
            btnMore.visibility = View.GONE
            showIconsGrid(cat.icons)
        } else if (isAllGridMode) {
            tvTopTitle.text = "All Icons ($totalIconsCount)"
            btnBack.visibility = View.GONE
            btnSearch.visibility = View.VISIBLE
            btnGridToggle.visibility = View.VISIBLE
            btnMore.visibility = View.VISIBLE
            showIconsGrid(allUniqueIcons)
        } else {
            tvTopTitle.text = if (isPickerMode) "Pick Icon" else "Icons"
            btnBack.visibility = View.GONE
            btnSearch.visibility = View.VISIBLE
            btnGridToggle.visibility = View.VISIBLE
            btnMore.visibility = View.VISIBLE
            showCategorySections()
        }
    }

    private fun showCategorySections() {
        if (rvIcons.layoutManager !is LinearLayoutManager || rvIcons.layoutManager is GridLayoutManager) {
            rvIcons.layoutManager = LinearLayoutManager(this)
            rvIcons.setPadding(0, 0, 0, dp(16))
        }
        val adapter = sectionsAdapter ?: CategorySectionsAdapter(
            categories = categories,
            loader = iconLoader,
            lightPreview = lightPreviewMode,
            onCategoryClick = { cat ->
                activeCategory = cat
                renderIconsView()
            },
            onIconClick = { item -> handleIconTap(item) }
        ).also { sectionsAdapter = it }

        if (rvIcons.adapter !== adapter) {
            rvIcons.adapter = adapter
        }
        adapter.update(categories, lightPreviewMode)
    }

    private fun showIconsGrid(items: List<IconItem>) {
        if (rvIcons.layoutManager !is GridLayoutManager) {
            rvIcons.layoutManager = GridLayoutManager(this, 4)
            rvIcons.setPadding(dp(10), dp(4), dp(10), dp(16))
        }
        val adapter = gridAdapter ?: IconGridAdapter(
            items = items,
            loader = iconLoader,
            lightPreview = lightPreviewMode,
            onIconClick = { item -> handleIconTap(item) }
        ).also { gridAdapter = it }

        if (rvIcons.adapter !== adapter) {
            rvIcons.adapter = adapter
        }
        adapter.update(items, lightPreviewMode)
    }

    private fun applyIconSearch(query: String) {
        val q = query.trim().lowercase()
        val pool = activeCategory?.icons ?: allUniqueIcons
        val filtered = if (q.isEmpty()) pool else pool.filter {
            it.label.lowercase().contains(q) || it.drawable.contains(q)
        }
        showIconsGrid(filtered)
    }

    private fun handleIconTap(item: IconItem) {
        if (isPickerMode) {
            returnPickedIcon(item)
            return
        }
        showIconPreviewDialog(item)
    }

    private fun returnPickedIcon(item: IconItem) {
        val drawable = iconLoader.load(item.drawable, false)
        if (drawable == null) {
            Toast.makeText(this, "Icon unavailable", Toast.LENGTH_SHORT).show()
            return
        }
        val bmp = Bitmap.createBitmap(192, 192, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bmp)
        drawable.setBounds(0, 0, 192, 192)
        drawable.draw(canvas)

        val result = Intent().apply {
            putExtra(Intent.EXTRA_SHORTCUT_ICON, bmp)
            putExtra("icon", bmp)
        }
        setResult(Activity.RESULT_OK, result)
        finish()
    }

    private fun showIconPreviewDialog(item: IconItem) {
        val dialog = Dialog(this)
        dialog.requestWindowFeature(Window.FEATURE_NO_TITLE)
        dialog.setContentView(R.layout.dialog_icon_preview)
        dialog.window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
        dialog.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.88).toInt(),
            ViewGroup.LayoutParams.WRAP_CONTENT
        )

        dialog.findViewById<ImageView>(R.id.imgPreviewDark)
            .setImageDrawable(iconLoader.load(item.drawable, false))
        dialog.findViewById<ImageView>(R.id.imgPreviewLight)
            .setImageDrawable(iconLoader.load(item.drawable, true))
        dialog.findViewById<TextView>(R.id.tvPreviewLabel).text = item.label
        dialog.findViewById<TextView>(R.id.tvPreviewDrawable).text = item.drawable
        dialog.findViewById<View>(R.id.btnClosePreview).setOnClickListener { dialog.dismiss() }
        dialog.show()
    }

    // --- Home Tab ---
    private fun setupHomeActions() {
        findViewById<View>(R.id.btnQuickApply).setOnClickListener {
            applyToSmartLauncher()
        }
        findViewById<View>(R.id.btnTogglePreviewMode).setOnClickListener {
            lightPreviewMode = !lightPreviewMode
            updatePreviewToggleText()
            bottomNav.selectedItemId = R.id.nav_icons
        }
        findViewById<View>(R.id.btnHomeBrowseIcons).setOnClickListener {
            bottomNav.selectedItemId = R.id.nav_icons
        }
        findViewById<View>(R.id.btnHomeWallpapers).setOnClickListener {
            bottomNav.selectedItemId = R.id.nav_wallpapers
        }
    }

    private fun updatePreviewToggleText() {
        findViewById<TextView>(R.id.btnTogglePreviewMode).text =
            if (lightPreviewMode) "Switch Icons Tab to Dark Preview"
            else "Switch Icons Tab to Light Preview"
    }

    // --- Wallpapers Tab ---
    private fun setupWallpapersSection() {
        rvWallpapers = findViewById(R.id.rvWallpapers)
        rvWallpapers.layoutManager = GridLayoutManager(this, 2)
        wallAdapter = WallpaperAdapter(emptyList()) { wall ->
            showWallpaperPreview(wall)
        }
        rvWallpapers.adapter = wallAdapter

        findViewById<View>(R.id.btnRetryWalls).setOnClickListener {
            loadWallpapersAsync()
        }
    }

    private fun loadWallpapersAsync() {
        val errorBox = findViewById<View>(R.id.wallErrorBox)
        errorBox.visibility = View.GONE
        progressCenter.visibility = View.VISIBLE

        scope.launch {
            val result = withContext(Dispatchers.IO) {
                try {
                    val jsonStr = URL(WALLPAPERS_JSON_URL).readText()
                    val arr = JSONObject(jsonStr).getJSONArray("wallpapers")
                    val list = ArrayList<WallpaperItem>(arr.length())
                    for (i in 0 until arr.length()) {
                        val o = arr.getJSONObject(i)
                        list.add(
                            WallpaperItem(
                                id = o.getString("id"),
                                name = o.getString("name"),
                                category = o.optString("category", "AMOLED"),
                                url = o.getString("url"),
                                thumb = o.optString("thumb", o.getString("url"))
                            )
                        )
                    }
                    list
                } catch (_: Exception) {
                    null
                }
            }

            progressCenter.visibility = View.GONE
            if (result.isNullOrEmpty()) {
                errorBox.visibility = View.VISIBLE
            } else {
                wallsLoaded = true
                allWallpapers = result
                buildWallpaperChips()
                filterWallpapers("All")
            }
        }
    }

    private fun buildWallpaperChips() {
        val container = findViewById<LinearLayout>(R.id.wallCategoryChips)
        container.removeAllViews()
        val cats = listOf("All") + allWallpapers.map { it.category }.distinct()

        for (cat in cats) {
            val chip = TextView(this).apply {
                text = cat
                textSize = 12.5f
                setPadding(dp(14), dp(8), dp(14), dp(8))
                val lp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT,
                    ViewGroup.LayoutParams.WRAP_CONTENT
                )
                lp.marginEnd = dp(8)
                layoutParams = lp
                setOnClickListener {
                    activeWallCategory = cat
                    filterWallpapers(cat)
                    refreshChipStyles(container)
                }
            }
            container.addView(chip)
        }
        refreshChipStyles(container)
    }

    private fun refreshChipStyles(container: LinearLayout) {
        for (i in 0 until container.childCount) {
            val tv = container.getChildAt(i) as TextView
            val active = tv.text.toString() == activeWallCategory
            tv.setBackgroundResource(if (active) R.drawable.bg_button_red else R.drawable.bg_button_outline)
            tv.setTextColor(if (active) Color.WHITE else Color.parseColor("#CCCCCC"))
        }
    }

    private fun filterWallpapers(category: String) {
        val list = if (category == "All") allWallpapers else allWallpapers.filter { it.category == category }
        wallAdapter.update(list)
    }

    private fun showWallpaperPreview(wall: WallpaperItem) {
        val dialog = Dialog(this, android.R.style.Theme_Black_NoTitleBar_Fullscreen)
        dialog.setContentView(R.layout.dialog_wallpaper_preview)

        val img = dialog.findViewById<ImageView>(R.id.imgWallFull)
        val pb = dialog.findViewById<ProgressBar>(R.id.pbWallLoading)
        dialog.findViewById<TextView>(R.id.tvWallPreviewTitle).text = wall.name
        dialog.findViewById<TextView>(R.id.tvWallPreviewCat).text = wall.category
        dialog.findViewById<View>(R.id.btnCloseWall).setOnClickListener { dialog.dismiss() }

        Glide.with(this).load(wall.url).thumbnail(Glide.with(this).load(wall.thumb)).into(img)
        pb.visibility = View.GONE

        fun applyWall(flags: Int, label: String) {
            pb.visibility = View.VISIBLE
            scope.launch {
                val ok = withContext(Dispatchers.IO) {
                    try {
                        val bmp = Glide.with(applicationContext).asBitmap().load(wall.url).submit().get()
                        val wm = WallpaperManager.getInstance(applicationContext)
                        wm.setBitmap(bmp, null, true, flags)
                        true
                    } catch (_: Exception) {
                        false
                    }
                }
                pb.visibility = View.GONE
                Toast.makeText(
                    this@MainActivity,
                    if (ok) "Wallpaper set on $label" else "Failed to set wallpaper",
                    Toast.LENGTH_SHORT
                ).show()
                if (ok) dialog.dismiss()
            }
        }

        dialog.findViewById<View>(R.id.btnSetHome).setOnClickListener {
            applyWall(WallpaperManager.FLAG_SYSTEM, "Home Screen")
        }
        dialog.findViewById<View>(R.id.btnSetLock).setOnClickListener {
            applyWall(WallpaperManager.FLAG_LOCK, "Lock Screen")
        }
        dialog.findViewById<View>(R.id.btnSetBoth).setOnClickListener {
            applyWall(WallpaperManager.FLAG_SYSTEM or WallpaperManager.FLAG_LOCK, "Home & Lock")
        }

        dialog.show()
    }

    // --- Apply Tab ---
    private fun setupApplySection() {
        rvLaunchers = findViewById(R.id.rvLaunchers)
        rvLaunchers.layoutManager = LinearLayoutManager(this)

        val definitions = listOf(
            LauncherInfo("Smart Launcher 6", listOf("ginlemon.flowerfree", "ginlemon.flowerpro"), "Full Adaptive Support"),
            LauncherInfo("Nova Launcher", listOf("com.teslacoilsw.launcher"), "Adaptive + Masking"),
            LauncherInfo("Lawnchair", listOf("app.lawnchair", "app.lawnchair.play", "ch.deletescape.lawnchair.plah"), "Adaptive Support"),
            LauncherInfo("Niagara Launcher", listOf("bitpit.launcher"), "Adaptive Support"),
            LauncherInfo("Hyperion Launcher", listOf("projekt.launcher"), "Adaptive Support"),
            LauncherInfo("Action Launcher", listOf("com.actionlauncher.playstore"), "Icon Pack Support"),
            LauncherInfo("Apex Launcher", listOf("com.anddoes.launcher"), "Icon Pack Support"),
            LauncherInfo("ADW Launcher", listOf("org.adw.launcher", "org.adwfreak.launcher"), "Icon Pack Support")
        )

        val resolved = definitions.map { def ->
            val foundPkg = def.packages.firstOrNull { isPackageInstalled(it) }
            def.copy(isInstalled = foundPkg != null, installedPackage = foundPkg)
        }.sortedByDescending { it.isInstalled }

        rvLaunchers.adapter = LauncherAdapter(resolved) { info ->
            applyToLauncher(info)
        }
    }

    private fun isPackageInstalled(pkg: String): Boolean {
        return try {
            packageManager.getPackageInfo(pkg, 0)
            true
        } catch (_: Exception) {
            false
        }
    }

    private fun applyToSmartLauncher() {
        try {
            val slIntent = Intent("ginlemon.smartlauncher.setGSLTHEME").apply {
                putExtra("package", packageName)
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            startActivity(slIntent)
            return
        } catch (_: Exception) {
        }

        val slPkg = listOf("ginlemon.flowerfree", "ginlemon.flowerpro").firstOrNull { isPackageInstalled(it) }
        if (slPkg != null) {
            val launch = packageManager.getLaunchIntentForPackage(slPkg)
            if (launch != null) {
                startActivity(launch)
                Toast.makeText(
                    this,
                    "In Smart Launcher: Settings → Global Appearance → Icon Appearance → Nothing",
                    Toast.LENGTH_LONG
                ).show()
                return
            }
        }
        Toast.makeText(this, "Smart Launcher 6 not detected on this device.", Toast.LENGTH_SHORT).show()
    }

    private fun applyToLauncher(info: LauncherInfo) {
        if (info.name.startsWith("Smart Launcher")) {
            applyToSmartLauncher()
            return
        }
        val intent = when (info.name) {
            "Nova Launcher" -> Intent("com.teslacoilsw.launcher.APPLY_ICON_THEME").apply {
                setPackage("com.teslacoilsw.launcher")
                putExtra("com.teslacoilsw.launcher.extra.ICON_THEME_TYPE", "GO")
                putExtra("com.teslacoilsw.launcher.extra.ICON_THEME_PACKAGE", packageName)
            }
            "Apex Launcher" -> Intent("com.anddoes.launcher.SET_THEME").apply {
                putExtra("com.anddoes.launcher.THEME_PACKAGE_NAME", packageName)
            }
            "Action Launcher" -> packageManager.getLaunchIntentForPackage("com.actionlauncher.playstore")?.apply {
                putExtra("apply_icon_pack", packageName)
            }
            "ADW Launcher" -> Intent("org.adw.launcher.SET_THEME").apply {
                putExtra("org.adw.launcher.theme.NAME", packageName)
            }
            else -> info.installedPackage?.let { packageManager.getLaunchIntentForPackage(it) }
        }

        try {
            if (intent != null) {
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(intent)
                Toast.makeText(this, "Applying Nothing on ${info.name}", Toast.LENGTH_SHORT).show()
                return
            }
        } catch (_: Exception) {
        }

        val fallback = info.installedPackage?.let { packageManager.getLaunchIntentForPackage(it) }
        if (fallback != null) {
            startActivity(fallback)
            Toast.makeText(this, "Select 'Nothing' inside ${info.name} icon settings.", Toast.LENGTH_LONG).show()
        } else {
            Toast.makeText(this, "${info.name} is not installed.", Toast.LENGTH_SHORT).show()
        }
    }

    // --- Request Tab (No Email Needed - Copy / Share to Telegram) ---
    private fun setupRequestSection() {
        rvRequestApps = findViewById(R.id.rvRequestApps)
        rvRequestApps.layoutManager = LinearLayoutManager(this)
        reqAdapter = RequestAppsAdapter(emptyList()) { updateRequestSummary() }
        rvRequestApps.adapter = reqAdapter

        findViewById<View>(R.id.btnSelectAllReq).setOnClickListener {
            val allSelected = unthemedApps.isNotEmpty() && unthemedApps.all { it.selected }
            unthemedApps.forEach { it.selected = !allSelected }
            reqAdapter.notifyDataSetChanged()
            updateRequestSummary()
        }

        findViewById<View>(R.id.btnCopyRequest).setOnClickListener {
            val payload = buildRequestPayload() ?: return@setOnClickListener
            val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            cm.setPrimaryClip(ClipData.newPlainText("Nothing Icon Request", payload))
            Toast.makeText(this, "Request copied! Paste it in Telegram.", Toast.LENGTH_SHORT).show()
        }

        findViewById<View>(R.id.btnShareRequest).setOnClickListener {
            val payload = buildRequestPayload() ?: return@setOnClickListener
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, "Nothing Icon Pack Request")
                putExtra(Intent.EXTRA_TEXT, payload)
            }
            startActivity(Intent.createChooser(share, "Share Icon Request"))
        }
    }

    private fun scanUnthemedAppsAsync() {
        progressCenter.visibility = View.VISIBLE
        scope.launch {
            val list = withContext(Dispatchers.IO) {
                val themedPkgs = HashSet<String>()
                try {
                    val xml = assets.open("appfilter.xml").bufferedReader().use { it.readText() }
                                        val rx = Regex("ComponentInfo\\{([^/]+)/")
                    rx.findAll(xml).forEach { m -> themedPkgs.add(m.groupValues[1]) }
                } catch (_: Exception) {
                }

                val mainIntent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                val apps = packageManager.queryIntentActivities(mainIntent, 0)
                val out = ArrayList<UnthemedApp>()
                val seen = HashSet<String>()

                for (ri in apps) {
                    val pkg = ri.activityInfo.packageName
                    if (pkg == packageName || pkg in themedPkgs || !seen.add(pkg)) continue
                    val label = ri.loadLabel(packageManager)?.toString() ?: pkg
                    val icon = try { ri.loadIcon(packageManager) } catch (_: Exception) { null }
                    out.add(UnthemedApp(label, pkg, ri.activityInfo.name, icon))
                }
                out.sortBy { it.name.lowercase() }
                out
            }

            requestLoaded = true
            unthemedApps = list
            progressCenter.visibility = View.GONE
            reqAdapter.update(unthemedApps)
            updateRequestSummary()
        }
    }

    private fun updateRequestSummary() {
        val count = unthemedApps.count { it.selected }
        val tv = findViewById<TextView>(R.id.tvRequestSummary)
        tv.text = if (unthemedApps.isEmpty()) {
            "All your installed apps are themed!"
        } else {
            "${unthemedApps.size} unthemed apps • $count selected"
        }
    }

    private fun buildRequestPayload(): String? {
        val picked = unthemedApps.filter { it.selected }
        if (picked.isEmpty()) {
            Toast.makeText(this, "Select at least one app first.", Toast.LENGTH_SHORT).show()
            return null
        }
        val sb = StringBuilder("Nothing Icon Pack - Icon Request (${picked.size} apps):\n\n")
        for (app in picked) {
            sb.append("<!-- ${app.name} -->\n")
            sb.append("<item component=\"ComponentInfo{${app.packageName}/${app.activityName}}\" drawable=\"\" />\n")
        }
        return sb.toString()
    }

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()
}
"""

FILES["app/src/main/java/com/nothing/adaptive/icons/MainActivity.kt"] = MAIN_ACTIVITY_KT.replace(
    "__WALLPAPERS_URL__", WALLPAPERS_URL
)


def main():
    for rel_path, content in FILES.items():
        p = Path(rel_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    print(f"Generated {len(FILES)} Android project files for Nothing Icon Pack.")


if __name__ == "__main__":
    main()
