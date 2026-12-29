#pragma once
#include "CaptureBuffer.h"
#include "RegionList.h"
#include "effects/EffectFactory.h"
#include <array>
#include <memory>

namespace pastel
{

/** Walks the block, finds which regions the playhead crosses, and hands each
    stretch to the right effect. One instance of every effect is built up
    front so process() never allocates. */
class PaintEngine
{
public:
    PaintEngine();

    void prepare (double sampleRate, int numChannels, int maxBlockSize);
    void reset();

    void process (juce::AudioBuffer<float>& buffer,
                  const CaptureBuffer& capture,
                  const std::vector<Region>& regions,
                  double ppqAtBlockStart,
                  double ppqPerSample,
                  double bpm);

private:
    std::array<std::unique_ptr<EffectBase>, numImplementedEffects> effects;
    double sr = 44100.0;
};

} // namespace pastel
