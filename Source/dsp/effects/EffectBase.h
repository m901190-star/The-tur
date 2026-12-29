#pragma once
#include "../CaptureBuffer.h"
#include "../Region.h"
#include <juce_audio_basics/juce_audio_basics.h>
#include <juce_dsp/juce_dsp.h>
#include <juce_graphics/juce_graphics.h>

namespace pastel
{

/** Everything an effect needs to know for one slice of one block. */
struct EffectContext
{
    const CaptureBuffer* capture   = nullptr;
    double ppqAtStart              = 0.0;   // ppq of the slice's first sample
    double ppqPerSample            = 0.0;
    double regionStartPpq          = 0.0;
    double regionEndPpq            = 0.0;
    double sampleRate              = 44100.0;
    double bpm                     = 120.0;
    const RegionParams* params     = nullptr;

    float  p (int i) const noexcept
    {
        return params != nullptr && juce::isPositiveAndBelow (i, numRegionParams)
                 ? (*params)[(size_t) i] : 0.5f;
    }
    double ppqAt (int sample) const noexcept { return ppqAtStart + ppqPerSample * sample; }
    /** 0 at the region's start, 1 at its end. */
    double progressAt (int sample) const noexcept
    {
        const double len = regionEndPpq - regionStartPpq;
        return len > 0.0 ? juce::jlimit (0.0, 1.0, (ppqAt (sample) - regionStartPpq) / len) : 0.0;
    }
};

class EffectBase
{
public:
    virtual ~EffectBase() = default;

    virtual void prepare (double sampleRate, int numChannels, int maxBlockSize) = 0;
    virtual void reset() = 0;

    /** Rewrite [start, start+num) of `buffer` in place. On entry the buffer
        holds the live input; on exit it holds what the listener should hear. */
    virtual void process (const EffectContext&, juce::AudioBuffer<float>& buffer,
                          int start, int num) = 0;
};

/** What the palette and the inspector show for one effect. */
struct EffectInfo
{
    const char* name;
    const char* blurb;
    juce::uint32 colour;                 // 0xRRGGBB
    const char* paramNames[numRegionParams];
    RegionParams defaults;
};

/** Note division helper shared by the rhythmic effects. */
inline double divisionInPpq (float normalised) noexcept
{
    // 1/1, 1/2, 1/4, 1/8, 1/8T, 1/16, 1/16T, 1/32
    static constexpr double table[] = { 4.0, 2.0, 1.0, 0.5, 1.0 / 3.0, 0.25, 1.0 / 6.0, 0.125 };
    constexpr int n = (int) (sizeof (table) / sizeof (table[0]));
    const int i = juce::jlimit (0, n - 1, (int) (normalised * (n - 1) + 0.5f));
    return table[i];
}

inline juce::String divisionName (float normalised)
{
    static const char* names[] = { "1/1", "1/2", "1/4", "1/8", "1/8T", "1/16", "1/16T", "1/32" };
    constexpr int n = (int) (sizeof (names) / sizeof (names[0]));
    return names[juce::jlimit (0, n - 1, (int) (normalised * (n - 1) + 0.5f))];
}

} // namespace pastel
