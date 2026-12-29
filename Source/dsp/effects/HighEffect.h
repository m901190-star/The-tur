#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Telephone: a narrow band, driven a little, with the ends thrown away. */
class HighEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    juce::dsp::StateVariableTPTFilter<float> hp, lp, peak;
    double sr = 44100.0;
};
}
