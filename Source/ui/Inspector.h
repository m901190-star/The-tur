#pragma once
#include "Widgets.h"
#include "../PluginProcessor.h"
#include <array>

namespace pastel
{

/** The six knobs under the display. They edit the selected region, or,
    with nothing selected, the defaults the next painted region takes. */
class Inspector : public juce::Component
{
public:
    explicit Inspector (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void resized() override;

    /** Reloads the knobs from whatever is selected now. */
    void refresh();

private:
    juce::String formatParam (int index, double value) const;
    int  activeEffect() const;

    PastelProcessor& processor;
    std::array<std::unique_ptr<RingKnob>, numRegionParams> knobs;
    RegionParams pending;                 // used when no region is selected
    bool loading = false;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (Inspector)
};

} // namespace pastel
