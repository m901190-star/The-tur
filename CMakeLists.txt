cmake_minimum_required(VERSION 3.22)

project(Pastel VERSION 0.1.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_OSX_DEPLOYMENT_TARGET "10.15" CACHE STRING "Minimum macOS version")
set(CMAKE_OSX_ARCHITECTURES "arm64;x86_64" CACHE STRING "macOS architectures")

# ---------------------------------------------------------------- JUCE
# Set FETCHCONTENT_SOURCE_DIR_JUCE to a local checkout to skip the download.
include(FetchContent)
FetchContent_Declare(JUCE
    GIT_REPOSITORY https://github.com/juce-framework/JUCE.git
    GIT_TAG        8.0.4
    GIT_SHALLOW    TRUE)
FetchContent_MakeAvailable(JUCE)

# ---------------------------------------------------------------- plugin
juce_add_plugin(Pastel
    PLUGIN_MANUFACTURER_CODE    Pstl
    PLUGIN_CODE                 Pst1
    COMPANY_NAME                "Pastel Audio"
    BUNDLE_ID                   com.pastelaudio.pastel
    PRODUCT_NAME                "Pastel"
    DESCRIPTION                 "Paint effects onto your vocal"

    FORMATS                     AU VST3 Standalone
    VST3_CATEGORIES             Fx Modulation Pitch
    AU_MAIN_TYPE                kAudioUnitType_Effect

    IS_SYNTH                    FALSE
    NEEDS_MIDI_INPUT            FALSE
    NEEDS_MIDI_OUTPUT           FALSE
    IS_MIDI_EFFECT              FALSE
    EDITOR_WANTS_KEYBOARD_FOCUS TRUE
    COPY_PLUGIN_AFTER_BUILD     FALSE)

juce_generate_juce_header(Pastel)

target_sources(Pastel PRIVATE
    Source/PluginProcessor.cpp
    Source/PluginEditor.cpp

    Source/dsp/CaptureBuffer.cpp
    Source/dsp/RegionList.cpp
    Source/dsp/PaintEngine.cpp
    Source/dsp/effects/EffectFactory.cpp
    Source/dsp/effects/ChopEffect.cpp
    Source/dsp/effects/StutterEffect.cpp
    Source/dsp/effects/ReverseEffect.cpp
    Source/dsp/effects/TapeStopEffect.cpp
    Source/dsp/effects/HarmonyEffect.cpp
    Source/dsp/effects/WashEffect.cpp
    Source/dsp/effects/ThrowEffect.cpp
    Source/dsp/effects/DropEffect.cpp
    Source/dsp/effects/ChoirEffect.cpp
    Source/dsp/effects/RobotEffect.cpp
    Source/dsp/effects/WhisperEffect.cpp
    Source/dsp/effects/ShiftEffect.cpp
    Source/dsp/effects/HighEffect.cpp
    Source/dsp/effects/MuteEffect.cpp

    Source/ui/Theme.cpp
    Source/ui/Widgets.cpp
    Source/ui/PaintCanvas.cpp
    Source/ui/RegionRenderer.cpp
    Source/ui/PaletteRail.cpp
    Source/ui/Inspector.cpp
    Source/ui/TransportBar.cpp)

target_include_directories(Pastel PRIVATE Source)

target_compile_definitions(Pastel PUBLIC
    JUCE_WEB_BROWSER=0
    JUCE_USE_CURL=0
    JUCE_VST3_CAN_REPLACE_VST2=0
    JUCE_DISPLAY_SPLASH_SCREEN=0
    JUCE_REPORT_APP_USAGE=0)

target_link_libraries(Pastel PRIVATE
    juce::juce_audio_utils
    juce::juce_dsp
    PUBLIC
    juce::juce_recommended_config_flags
    juce::juce_recommended_lto_flags
    juce::juce_recommended_warning_flags)

# ---------------------------------------------------------------- tests
# A console harness that runs the audio path with a fake host playhead.
# Not part of the plugin; build with: cmake --build build --target PastelOfflineRender
juce_add_console_app(PastelOfflineRender PRODUCT_NAME "PastelOfflineRender")

target_sources(PastelOfflineRender PRIVATE
    Tests/OfflineRender.cpp
    Source/PluginProcessor.cpp
    Source/PluginEditor.cpp
    Source/dsp/CaptureBuffer.cpp
    Source/dsp/RegionList.cpp
    Source/dsp/PaintEngine.cpp
    Source/dsp/effects/EffectFactory.cpp
    Source/dsp/effects/ChopEffect.cpp
    Source/dsp/effects/StutterEffect.cpp
    Source/dsp/effects/ReverseEffect.cpp
    Source/dsp/effects/TapeStopEffect.cpp
    Source/dsp/effects/HarmonyEffect.cpp
    Source/dsp/effects/WashEffect.cpp
    Source/dsp/effects/ThrowEffect.cpp
    Source/dsp/effects/DropEffect.cpp
    Source/dsp/effects/ChoirEffect.cpp
    Source/dsp/effects/RobotEffect.cpp
    Source/dsp/effects/WhisperEffect.cpp
    Source/dsp/effects/ShiftEffect.cpp
    Source/dsp/effects/HighEffect.cpp
    Source/dsp/effects/MuteEffect.cpp
    Source/ui/Theme.cpp
    Source/ui/Widgets.cpp
    Source/ui/PaintCanvas.cpp
    Source/ui/RegionRenderer.cpp
    Source/ui/PaletteRail.cpp
    Source/ui/Inspector.cpp
    Source/ui/TransportBar.cpp)

target_include_directories(PastelOfflineRender PRIVATE Source)

target_compile_definitions(PastelOfflineRender PRIVATE
    JUCE_WEB_BROWSER=0
    JUCE_USE_CURL=0
    JUCE_STANDALONE_APPLICATION=1
    JUCE_DISPLAY_SPLASH_SCREEN=0
    JUCE_REPORT_APP_USAGE=0)

target_link_libraries(PastelOfflineRender PRIVATE
    juce::juce_audio_utils
    juce::juce_dsp
    juce::juce_recommended_config_flags)

juce_add_console_app(PastelUiSnapshot PRODUCT_NAME "PastelUiSnapshot")

target_sources(PastelUiSnapshot PRIVATE
    Tests/UiSnapshot.cpp
    Source/PluginProcessor.cpp
    Source/PluginEditor.cpp
    Source/dsp/CaptureBuffer.cpp
    Source/dsp/RegionList.cpp
    Source/dsp/PaintEngine.cpp
    Source/dsp/effects/EffectFactory.cpp
    Source/dsp/effects/ChopEffect.cpp
    Source/dsp/effects/StutterEffect.cpp
    Source/dsp/effects/ReverseEffect.cpp
    Source/dsp/effects/TapeStopEffect.cpp
    Source/dsp/effects/HarmonyEffect.cpp
    Source/dsp/effects/WashEffect.cpp
    Source/dsp/effects/ThrowEffect.cpp
    Source/dsp/effects/DropEffect.cpp
    Source/dsp/effects/ChoirEffect.cpp
    Source/dsp/effects/RobotEffect.cpp
    Source/dsp/effects/WhisperEffect.cpp
    Source/dsp/effects/ShiftEffect.cpp
    Source/dsp/effects/HighEffect.cpp
    Source/dsp/effects/MuteEffect.cpp
    Source/ui/Theme.cpp
    Source/ui/Widgets.cpp
    Source/ui/PaintCanvas.cpp
    Source/ui/RegionRenderer.cpp
    Source/ui/PaletteRail.cpp
    Source/ui/Inspector.cpp
    Source/ui/TransportBar.cpp)

target_link_libraries(PastelUiSnapshot PRIVATE
    juce::juce_audio_utils
    juce::juce_dsp
    juce::juce_recommended_config_flags)
target_compile_definitions(PastelUiSnapshot PRIVATE
    JUCE_WEB_BROWSER=0
    JUCE_USE_CURL=0
    JUCE_STANDALONE_APPLICATION=1
    JUCE_DISPLAY_SPLASH_SCREEN=0
    JUCE_REPORT_APP_USAGE=0)
