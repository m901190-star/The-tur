#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include "dsp/CaptureBuffer.h"
#include "dsp/RegionList.h"
#include "dsp/PaintEngine.h"

namespace pastel
{

class PastelProcessor : public juce::AudioProcessor
{
public:
    PastelProcessor();
    ~PastelProcessor() override = default;

    // ---- AudioProcessor ----
    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported (const BusesLayout&) const override;
    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;

    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override { return true; }

    const juce::String getName() const override { return "Pastel"; }
    bool acceptsMidi()  const override { return false; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    double getTailLengthSeconds() const override { return 3.0; }

    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return "Default"; }
    void changeProgramName (int, const juce::String&) override {}

    void getStateInformation (juce::MemoryBlock&) override;
    void setStateInformation (const void*, int) override;

    // ---- Pastel ----
    RegionList&         getRegions()  noexcept { return regions; }
    const CaptureBuffer& getCapture() const noexcept { return capture; }

    /** Arm the capture buffer. It fills while the host transport rolls. */
    void setCapturing (bool shouldCapture) noexcept { capturing.store (shouldCapture); }
    bool isCapturing() const noexcept { return capturing.load(); }
    void clearCapture();

    double getWindowPpq() const noexcept   { return capture.windowPpq(); }
    double getPlayheadPpq() const noexcept { return playheadPpq.load(); }
    double getBpm() const noexcept         { return bpm.load(); }
    bool   isPlaying() const noexcept      { return transportRunning.load(); }

    /** Which palette entry a new region gets. */
    void setSelectedEffect (int id) noexcept { selectedEffect.store (id); }
    int  getSelectedEffect() const noexcept  { return selectedEffect.load(); }

    void setSelectedRegion (int id) noexcept { selectedRegion.store (id); }
    int  getSelectedRegion() const noexcept  { return selectedRegion.load(); }

private:
    CaptureBuffer capture;
    RegionList    regions;
    PaintEngine   engine;

    std::atomic<bool>   capturing { true };
    std::atomic<bool>   transportRunning { false };
    std::atomic<double> playheadPpq { 0.0 };
    std::atomic<double> bpm { 120.0 };
    std::atomic<int>    selectedEffect { 0 };
    std::atomic<int>    selectedRegion { 0 };

    double beatsPerBar = 4.0;
    double windowBars  = 16.0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PastelProcessor)
};

} // namespace pastel
