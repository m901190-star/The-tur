#pragma once
#include "EffectBase.h"
#include <vector>

namespace pastel
{
/** Throws the voice away down a tempo-locked delay, ducking the dry so the
    repeats are what you hear. */
class ThrowEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    float readTap (int ch, double delaySamples) const noexcept;

    std::vector<std::vector<float>> line;
    int    writePos = 0;
    double sr = 44100.0;
    juce::dsp::StateVariableTPTFilter<float> damp;
};
}
