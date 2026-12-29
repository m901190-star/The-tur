#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Reverb bloom that grows across the region and keeps ringing past its end. */
class WashEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    juce::dsp::Reverb reverb;
    juce::dsp::StateVariableTPTFilter<float> highpass;
    double sr = 44100.0;
};
}
