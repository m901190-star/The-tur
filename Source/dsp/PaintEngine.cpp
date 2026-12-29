#include "PaintEngine.h"

namespace pastel
{

PaintEngine::PaintEngine()
{
    for (int i = 0; i < numImplementedEffects; ++i)
        effects[(size_t) i] = EffectFactory::create (i);
}

void PaintEngine::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    for (auto& e : effects)
        if (e != nullptr) e->prepare (sampleRate, numChannels, maxBlockSize);
}

void PaintEngine::reset()
{
    for (auto& e : effects)
        if (e != nullptr) e->reset();
}

void PaintEngine::process (juce::AudioBuffer<float>& buffer,
                           const CaptureBuffer& capture,
                           const std::vector<Region>& regions,
                           double ppqAtBlockStart,
                           double ppqPerSample,
                           double bpm)
{
    if (regions.empty() || ppqPerSample <= 0.0)
        return;

    const int numSamples = buffer.getNumSamples();

    // Regions are applied in list order, so a later one paints over an
    // earlier one where they overlap.
    for (const auto& r : regions)
    {
        if (! juce::isPositiveAndBelow (r.effectId, numImplementedEffects))
            continue;

        auto* fx = effects[(size_t) r.effectId].get();
        if (fx == nullptr || r.lengthPpq() <= 0.0)
            continue;

        // Which samples of this block fall inside the region?
        const double firstSample = (r.startPpq - ppqAtBlockStart) / ppqPerSample;
        const double lastSample  = (r.endPpq   - ppqAtBlockStart) / ppqPerSample;

        const int from = juce::jlimit (0, numSamples, (int) std::ceil  (firstSample));
        const int to   = juce::jlimit (0, numSamples, (int) std::floor (lastSample));
        const int num  = to - from;
        if (num <= 0)
            continue;

        EffectContext ctx;
        ctx.capture       = &capture;
        ctx.ppqAtStart    = ppqAtBlockStart + ppqPerSample * from;
        ctx.ppqPerSample  = ppqPerSample;
        ctx.regionStartPpq = r.startPpq;
        ctx.regionEndPpq   = r.endPpq;
        ctx.sampleRate    = sr;
        ctx.bpm           = bpm;
        ctx.params        = &r.params;

        fx->process (ctx, buffer, from, num);
    }
}

} // namespace pastel
