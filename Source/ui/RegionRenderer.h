#pragma once
#include "Theme.h"
#include "../dsp/Region.h"
#include <vector>

namespace pastel
{

/** Draws a painted region so the drawing says what the effect does.

    The colour is on the voice itself, not behind it: a region is the take
    redrawn in that effect's colour and cut the way that effect cuts it.
    Chop loses the gaps, Reverse is read backwards, TapeStop sags and fades,
    Harmony stacks, Wash has no edges. */
namespace RegionRenderer
{
    struct Peak { float top, bottom; };

    /** The take, in grey, wherever no region covers it. */
    void paintBareWave (juce::Graphics&, juce::Rectangle<float> canvas,
                        const std::vector<Peak>&, float midY, float amp,
                        const std::vector<juce::Range<float>>& covered);

    void paint (juce::Graphics&, int effectId, juce::Rectangle<float> canvas,
                float x0, float x1, const std::vector<Peak>&,
                float midY, float amp, bool selected);

    /** The small name tag at a region's foot. */
    void paintTag (juce::Graphics&, int effectId, juce::Rectangle<float> canvas,
                   float x0, float x1);

    /** A thumbnail of what the effect does, for the palette row. */
    void paintPreview (juce::Graphics&, int effectId, juce::Rectangle<float>);
}

} // namespace pastel
