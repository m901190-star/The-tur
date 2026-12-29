#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Rhythmic gate. Cuts the voice into slices on the host grid. */
class ChopEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    double sr = 44100.0;
    float  env = 0.0f;
};
}
