#pragma once
#include "InkWidgets.h"
#include "../PluginProcessor.h"
#include <array>

namespace pastel
{

/** The six knobs for whichever region is selected, plus its name card. */
class Inspector : public juce::Component
{
public:
    explicit Inspector (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void resized() override;

    /** Re-read the selected region and relabel everything. */
    void refresh();

private:
    PastelProcessor& processor;

    std::array<std::unique_ptr<BrushKnob>, numRegionParams> knobs;
    InkButton audition { "Audition", InkButton::solid };
    InkButton deleteBtn { "Delete" };

    int shownEffect = -1;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (Inspector)
};

} // namespace pastel
