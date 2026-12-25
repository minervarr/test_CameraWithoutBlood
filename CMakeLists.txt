# test_CameraWithoutBlood: checks of the CameraWithoutBlood repository (Android camera app/library).
# The program lives in a SIBLING repository (src_CameraWithoutBlood, with its submodules initialised:
# git submodule update --init --recursive) and the documentation in doc_CameraWithoutBlood.
# The original repository had NO tests and NO CMakeLists that runs on the host. The tests registered here are NEW:
#   cwb_static_check            python syntax of the tools, .gitmodules layout (audio_engine = src_AudioEngine), no secrets / absolute paths
#   cwb_native_arm64_build      (only if the Android NDK + SDK cmake 3.22.1 are found) cross-build of libcamera_recorder.so (baseline equivalent);
#                               SKIPPED (exit 77) if libs/thirdparty/onnxruntime/lib/arm64-v8a/libonnxruntime.so is missing in src_
#   cwb_gradle_java_compile     (only if a gradle executable is found) :camera/:demo/:engine-audio compileDebugJavaWithJavac, offline
# Nothing here runs on a phone: camera, USB DAC, HEVC encoder, Vulkan on device and the .apk/.aar packaging are NOT tested.
#
#   cmake -S test_CameraWithoutBlood -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(camera_without_blood_tests VERSION 1.0.0 LANGUAGES NONE)

set(CWB_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src_CameraWithoutBlood" CACHE PATH
    "Path of the CameraWithoutBlood source repository (src_CameraWithoutBlood)")
set(CWB_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc_CameraWithoutBlood" CACHE PATH
    "Path of the CameraWithoutBlood documentation repository (doc_CameraWithoutBlood)")
get_filename_component(CWB_SRC_DIR "${CWB_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(CWB_DOC_DIR "${CWB_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${CWB_SRC_DIR}/camera/src/main/cpp/CMakeLists.txt")
  message(FATAL_ERROR
    "test_CameraWithoutBlood: the program (src_CameraWithoutBlood) was not found at '${CWB_SRC_DIR}'.\n"
    "Clone/place src_CameraWithoutBlood next to test_CameraWithoutBlood, or pass -DCWB_SRC_DIR=/path/to/src_CameraWithoutBlood.")
endif()
if(NOT EXISTS "${CWB_DOC_DIR}/CLAUDE.md")
  message(STATUS "test_CameraWithoutBlood: doc_CameraWithoutBlood not found at '${CWB_DOC_DIR}' (no test needs it).")
endif()

# Engines the app builds against (default: siblings of the source repo, as in src_'s CMakeLists)
get_filename_component(_cwb_parent "${CWB_SRC_DIR}/.." ABSOLUTE)
set(CWB_VK_CANVAS_DIR   "${_cwb_parent}/src_VkCanvasLbLaw"   CACHE PATH "src_VkCanvasLbLaw checkout")
set(CWB_FONT_ENGINE_DIR "${_cwb_parent}/src_VulkanFontEngine" CACHE PATH "src_VulkanFontEngine checkout")
set(CWB_VKC_DIR         "${_cwb_parent}/src_VkCompute"        CACHE PATH "src_VkCompute checkout")

find_package(Python3 REQUIRED COMPONENTS Interpreter)
enable_testing()

add_test(NAME cwb_static_check
         COMMAND ${Python3_EXECUTABLE} -B -I ${CMAKE_CURRENT_SOURCE_DIR}/tests/static_check.py
                 "${CWB_SRC_DIR}" "${CMAKE_CURRENT_SOURCE_DIR}")

# ---- native cross-build (Android NDK) ----
set(CWB_NDK "" CACHE PATH "Android NDK root (default: \$ANDROID_NDK_HOME or <sdk>/ndk/29.0.14206865)")
set(CWB_SDK_CMAKE_BIN "" CACHE PATH "bin dir of the Android SDK cmake 3.22.1 (cmake+ninja)")
set(_sdk "$ENV{ANDROID_HOME}")
if(NOT _sdk)
  set(_sdk "$ENV{ANDROID_SDK_ROOT}")
endif()
if(NOT CWB_NDK)
  if(DEFINED ENV{ANDROID_NDK_HOME} AND EXISTS "$ENV{ANDROID_NDK_HOME}/build/cmake/android.toolchain.cmake")
    set(CWB_NDK "$ENV{ANDROID_NDK_HOME}")
  elseif(_sdk AND EXISTS "${_sdk}/ndk/29.0.14206865/build/cmake/android.toolchain.cmake")
    set(CWB_NDK "${_sdk}/ndk/29.0.14206865")
  endif()
endif()
if(NOT CWB_SDK_CMAKE_BIN AND _sdk AND EXISTS "${_sdk}/cmake/3.22.1/bin/cmake")
  set(CWB_SDK_CMAKE_BIN "${_sdk}/cmake/3.22.1/bin")
endif()
if(CWB_NDK AND CWB_SDK_CMAKE_BIN)
  add_test(NAME cwb_native_arm64_build
           COMMAND ${Python3_EXECUTABLE} -B -I ${CMAKE_CURRENT_SOURCE_DIR}/tests/native_build_gate.py
                   "${CWB_SRC_DIR}" ${CMAKE_COMMAND}
                   -DSRC_DIR=${CWB_SRC_DIR} -DBIN_DIR=${CMAKE_BINARY_DIR}/native_arm64
                   -DNDK=${CWB_NDK} -DCMAKE_BIN=${CWB_SDK_CMAKE_BIN}
                   -DVK_CANVAS_DIR=${CWB_VK_CANVAS_DIR} -DFONT_ENGINE_DIR=${CWB_FONT_ENGINE_DIR} -DVKC_DIR=${CWB_VKC_DIR}
                   -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/native_build.cmake)
  set_tests_properties(cwb_native_arm64_build PROPERTIES TIMEOUT 3600 SKIP_RETURN_CODE 77)
else()
  message(STATUS "test_CameraWithoutBlood: Android NDK/SDK cmake 3.22.1 not found -> cwb_native_arm64_build NOT registered (set ANDROID_HOME or -DCWB_NDK/-DCWB_SDK_CMAKE_BIN)")
endif()

# ---- Java compile through Gradle (offline: needs AGP already in the gradle cache) ----
set(CWB_GRADLE "" CACHE FILEPATH "gradle executable (default: first 'gradle' on PATH)")
if(NOT CWB_GRADLE)
  find_program(CWB_GRADLE_FOUND gradle)
  if(CWB_GRADLE_FOUND)
    set(CWB_GRADLE "${CWB_GRADLE_FOUND}")
  endif()
endif()
if(CWB_GRADLE AND _sdk)
  add_test(NAME cwb_gradle_java_compile
           COMMAND ${CMAKE_COMMAND} -E env ANDROID_HOME=${_sdk}
                   "${CWB_GRADLE}" --offline --rerun-tasks -q -p ${CWB_SRC_DIR} -PvkCanvasDir=${CWB_VK_CANVAS_DIR}
                   :camera:compileDebugJavaWithJavac :demo:compileDebugJavaWithJavac :engine-audio:compileDebugJavaWithJavac)
  set_tests_properties(cwb_gradle_java_compile PROPERTIES TIMEOUT 1800)
else()
  message(STATUS "test_CameraWithoutBlood: gradle or ANDROID_HOME not found -> cwb_gradle_java_compile NOT registered (-DCWB_GRADLE=/path/to/gradle)")
endif()
