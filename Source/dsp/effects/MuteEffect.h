#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Silence, with edges soft enough not to click. */
class MuteEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    double sr = 44100.0;
    float  env = 1.0f;
};
}
