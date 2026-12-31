cmake_minimum_required(VERSION 3.20)
project(phantom_ui_smoke LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(LVGL_DIR "${CMAKE_CURRENT_LIST_DIR}/../../lvgl" CACHE PATH "LVGL 9.6.0 checkout")
set(UI_DIR "${CMAKE_CURRENT_LIST_DIR}/../../device-ui" CACHE PATH "Patched Meshtastic Device UI checkout")
set(LV_CONF_SKIP ON CACHE BOOL "Use native default LVGL config" FORCE)
set(CONFIG_LV_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(CONFIG_LV_BUILD_DEMOS OFF CACHE BOOL "" FORCE)
set(CONFIG_LV_USE_THORVG OFF CACHE BOOL "" FORCE)
set(CONFIG_LV_USE_THORVG_INTERNAL OFF CACHE BOOL "" FORCE)
set(LV_FETCH_DEPENDENCIES OFF CACHE BOOL "" FORCE)
add_subdirectory("${LVGL_DIR}" lvgl-build)
add_executable(phantom_smoke test_boot.cpp "${UI_DIR}/source/graphics/TFT/PhantomBrand.cpp" "${UI_DIR}/generated/ui_320x240/ui_font_montserrat_14.c")
target_compile_definitions(phantom_smoke PRIVATE VIEW_320x240)
target_include_directories(phantom_smoke PRIVATE "${UI_DIR}/include" "${UI_DIR}/generated/ui_320x240" "${LVGL_DIR}")
target_link_libraries(phantom_smoke PRIVATE lvgl::lvgl)
enable_testing()
add_test(NAME boot_branding COMMAND phantom_smoke)

# Dashboard uses generated UI assets and two built-in symbol fonts. Host-only LVGL has a larger pool.
target_compile_definitions(lvgl PUBLIC LV_MEM_SIZE=5242880 LV_FONT_MONTSERRAT_10=1 LV_FONT_MONTSERRAT_16=1)
file(GLOB GENERATED_C CONFIGURE_DEPENDS "${UI_DIR}/generated/ui_320x240/*.c")
add_executable(phantom_dashboard render_dashboard.cpp ${GENERATED_C}
  "${UI_DIR}/locale/lv_i18n.c"
  "${UI_DIR}/source/graphics/TFT/Themes.cpp"
  "${UI_DIR}/source/graphics/TFT/PhantomDashboard.cpp"
  "${UI_DIR}/source/graphics/TFT/PhantomBrand.cpp"
  "${UI_DIR}/source/graphics/TFT/PhantomFamilySettings.cpp")
target_compile_definitions(phantom_dashboard PRIVATE VIEW_320x240 T_DECK ARDUINO_ARCH_ESP32)
target_compile_options(phantom_dashboard PRIVATE -Wno-deprecated-declarations)
target_include_directories(phantom_dashboard PRIVATE "${CMAKE_CURRENT_LIST_DIR}/fake-esp32" "${UI_DIR}/include" "${UI_DIR}/locale" "${UI_DIR}/generated/ui_320x240" "${LVGL_DIR}")
target_link_libraries(phantom_dashboard PRIVATE lvgl::lvgl)
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/dashboard-preview")
add_test(NAME dashboard_layout COMMAND phantom_dashboard)

add_executable(phantom_tiles test_tile_provider.cpp "${UI_DIR}/source/graphics/map/TileProvider.cpp" "${UI_DIR}/source/graphics/map/MapTileSettings.cpp")
target_compile_definitions(phantom_tiles PRIVATE VIEW_320x240)
target_include_directories(phantom_tiles PRIVATE "${UI_DIR}/include" "${UI_DIR}/generated/ui_320x240" "${LVGL_DIR}")
target_link_libraries(phantom_tiles PRIVATE lvgl::lvgl)
add_test(NAME tile_url_resolution COMMAND phantom_tiles)

add_executable(phantom_family test_family.cpp "${UI_DIR}/source/graphics/TFT/PhantomFamilySettings.cpp")
target_include_directories(phantom_family PRIVATE "${UI_DIR}/include")
add_test(NAME family_config COMMAND phantom_family)

# Exercise ESP32-specific record logic with a fake in-memory Preferences adapter.
add_executable(phantom_preferences test_preferences.cpp "${UI_DIR}/source/graphics/TFT/PhantomFamilySettings.cpp")
target_compile_definitions(phantom_preferences PRIVATE ARDUINO_ARCH_ESP32)
target_include_directories(phantom_preferences PRIVATE "${UI_DIR}/include" "${CMAKE_CURRENT_LIST_DIR}/fake-esp32")
add_test(NAME family_preferences_mock COMMAND phantom_preferences)

add_executable(phantom_blackout test_blackout.cpp "${UI_DIR}/source/graphics/TFT/PhantomFamilySettings.cpp")
target_include_directories(phantom_blackout PRIVATE "${UI_DIR}/include")
add_test(NAME family_blackout_protocol COMMAND phantom_blackout)

# Protobuf headers required for the node and chat correlation test.
set(FIRMWARE_DIR "${UI_DIR}/../firmware" CACHE PATH "Patched Meshtastic firmware checkout")
set(NANOPB_DIR "${FIRMWARE_DIR}/.pio/libdeps/t-deck-tft/Nanopb" CACHE PATH "PlatformIO Nanopb directory")
if(EXISTS "${NANOPB_DIR}/pb.h" AND EXISTS "${FIRMWARE_DIR}/src/mesh/generated")
  add_executable(phantom_modes_nodes_chat test_modes_nodes_chat.cpp
    "${UI_DIR}/source/graphics/common/NodeStore.cpp"
    "${UI_DIR}/source/graphics/common/VisibleNodeIndex.cpp"
    "${UI_DIR}/generated/ui_320x240/ui_font_montserrat_14.c")
  target_compile_definitions(phantom_modes_nodes_chat PRIVATE VIEW_320x240 UNIT_TEST)
  target_include_directories(phantom_modes_nodes_chat PRIVATE "${UI_DIR}/include" "${UI_DIR}/generated/ui_320x240" "${UI_DIR}/locale" "${UI_DIR}/src" "${LVGL_DIR}" "${FIRMWARE_DIR}/src" "${FIRMWARE_DIR}/src/mesh/generated" "${NANOPB_DIR}")
  target_link_libraries(phantom_modes_nodes_chat PRIVATE lvgl::lvgl)
  add_test(NAME modes_nodes_chat COMMAND phantom_modes_nodes_chat)
endif()
