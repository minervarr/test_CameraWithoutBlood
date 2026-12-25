# Cross-builds libcamera_recorder.so (arm64-v8a) with the Android NDK, exactly like the baseline of the original:
#   Android-SDK cmake 3.22.1 + ninja, Debug, c++_shared, android-26.
# Required -D: SRC_DIR BIN_DIR NDK CMAKE_BIN (dir with cmake+ninja) VK_CANVAS_DIR FONT_ENGINE_DIR VKC_DIR
foreach(v SRC_DIR BIN_DIR NDK CMAKE_BIN VK_CANVAS_DIR FONT_ENGINE_DIR VKC_DIR)
  if(NOT DEFINED ${v})
    message(FATAL_ERROR "native_build.cmake: -D${v}=... missing")
  endif()
endforeach()
file(REMOVE_RECURSE "${BIN_DIR}")
execute_process(COMMAND "${CMAKE_BIN}/cmake" -S "${SRC_DIR}/camera/src/main/cpp" -B "${BIN_DIR}" -G Ninja
    -DCMAKE_MAKE_PROGRAM=${CMAKE_BIN}/ninja -DCMAKE_BUILD_TYPE=Debug
    -DCMAKE_TOOLCHAIN_FILE=${NDK}/build/cmake/android.toolchain.cmake
    -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-26 -DANDROID_STL=c++_shared -DANDROID_NDK=${NDK}
    -DVK_CANVAS_DIR=${VK_CANVAS_DIR} -DFONT_ENGINE_DIR=${FONT_ENGINE_DIR} -DVKC_DIR=${VKC_DIR}
  RESULT_VARIABLE rc)
if(rc)
  message(FATAL_ERROR "configure failed rc=${rc}")
endif()
execute_process(COMMAND "${CMAKE_BIN}/cmake" --build "${BIN_DIR}" -j 6 RESULT_VARIABLE rc)
if(rc)
  message(FATAL_ERROR "build failed rc=${rc}")
endif()
if(NOT EXISTS "${BIN_DIR}/libcamera_recorder.so")
  message(FATAL_ERROR "libcamera_recorder.so was not produced")
endif()
message(STATUS "libcamera_recorder.so built")
