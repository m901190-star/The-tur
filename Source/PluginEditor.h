#pragma once
#include "PluginProcessor.h"
#include "ui/InkLookAndFeel.h"
#include "ui/PaintCanvas.h"
#include "ui/PaletteRail.h"
#include "ui/Inspector.h"
#include "ui/TransportBar.h"

namespace pastel
{

class PastelEditor : public juce::AudioProcessorEditor
{
public:
    explicit PastelEditor (PastelProcessor&);
    ~PastelEditor() override;

    void paint (juce::Graphics&) override;
    void resized() override;

private:
    PastelProcessor& processor;
    InkLookAndFeel   lookAndFeel;

    PaintCanvas  canvas;
    PaletteRail  rail;
    Inspector    inspector;
    TransportBar transport;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PastelEditor)
};

} // namespace pastel
