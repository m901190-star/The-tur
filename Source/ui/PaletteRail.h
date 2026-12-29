#pragma once
#include "Theme.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** The palette: one row per effect, down the left side.

    A click loads the brush, so the next drag on the display paints that
    effect. A double-click changes the selected region to it. Hovering a
    row shows a thumbnail of what that effect does to a voice. */
class PaletteRail : public juce::Component,
                    private juce::Timer
{
public:
    explicit PaletteRail (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void mouseDown (const juce::MouseEvent&) override;
    void mouseDoubleClick (const juce::MouseEvent&) override;
    void mouseMove (const juce::MouseEvent&) override;
    void mouseExit (const juce::MouseEvent&) override;

    std::function<void()> onSelectionChanged;

private:
    void timerCallback() override;
    int  rowAt (juce::Point<float>) const;
    juce::Rectangle<float> rowBounds (int index) const;

    PastelProcessor& processor;
    int   hovered = -1;
    float previewFade = 0.0f;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PaletteRail)
};

} // namespace pastel
