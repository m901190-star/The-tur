#pragma once
#include "EffectBase.h"
#include "PitchShifter.h"
#include <vector>

namespace pastel
{
/** An octave (or less) below, laid under the lead to give it weight. */
class DropEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    std::vector<PitchShifter> voices;
    juce::dsp::StateVariableTPTFilter<float> lowpass;
    double sr = 44100.0;
};
}
