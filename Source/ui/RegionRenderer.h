#pragma once
#include "InkLookAndFeel.h"
#include "../dsp/Region.h"
#include <vector>

namespace pastel
{

/** Draws a painted region so the drawing says what the effect does.

    Chop is cut into slices, Reverse runs backwards under chevrons, TapeStop
    droops and stretches, Harmony stacks ghost copies, Wash has no edges at
    all. Two regions never look alike unless they do the same thing. */
namespace RegionRenderer
{
    /** One point of the drawn envelope. */
    struct Peak { float top, bottom; };

    /** Paint a region's colour and its share of the waveform.
        `peaks` covers the whole visible canvas; x0/x1 are the region's edges. */
    void paint (juce::Graphics&, int effectId,
                juce::Rectangle<float> canvas,
                float x0, float x1,
                const std::vector<Peak>& peaks,
                float midY, float amp,
                bool selected);

    /** The black waveform outside every region. */
    void paintBareWave (juce::Graphics&, juce::Rectangle<float> canvas,
                        const std::vector<Peak>& peaks, float midY, float amp,
                        const std::vector<juce::Range<float>>& covered);

    /** The small name tag that sits at a region's bottom-left. */
    void paintTag (juce::Graphics&, int effectId, juce::Rectangle<float> canvas,
                   float x0, float x1, bool selected);
}

} // namespace pastel
