#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Plays the region backwards out of the capture buffer. */
class ReverseEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    double sr = 44100.0;
};
}
