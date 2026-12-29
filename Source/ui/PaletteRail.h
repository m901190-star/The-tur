#pragma once
#include "InkLookAndFeel.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** The colour palette down the left side. Picking one sets the colour the
    next stroke paints with; the chosen row is swiped with a marker in that
    effect's own colour. */
class PaletteRail : public juce::Component
{
public:
    explicit PaletteRail (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void mouseDown (const juce::MouseEvent&) override;
    void mouseMove (const juce::MouseEvent&) override;
    void mouseExit (const juce::MouseEvent&) override;

    std::function<void()> onEffectChosen;

private:
    int rowAt (int y) const;
    juce::Rectangle<float> rowBounds (int index) const;

    PastelProcessor& processor;
    int hovered = -1;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PaletteRail)
};

} // namespace pastel
