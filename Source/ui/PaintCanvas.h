#pragma once
#include "InkLookAndFeel.h"
#include "RegionRenderer.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** The paper. Shows the captured voice and lets you paint colour over it:
    drag across the waveform and that stretch becomes a region running the
    selected effect. */
class PaintCanvas : public juce::Component,
                    private juce::Timer
{
public:
    explicit PaintCanvas (PastelProcessor&);

    void paint (juce::Graphics&) override;
    void resized() override;

    void mouseDown (const juce::MouseEvent&) override;
    void mouseDrag (const juce::MouseEvent&) override;
    void mouseUp   (const juce::MouseEvent&) override;
    void mouseMove (const juce::MouseEvent&) override;

    std::function<void()> onSelectionChanged;

private:
    void timerCallback() override;
    void refreshEnvelope();

    float  ppqToX (double ppq) const;
    double xToPpq (float x) const;
    double snap (double ppq) const;
    juce::Rectangle<float> canvasArea() const;

    PastelProcessor& processor;

    std::vector<RegionRenderer::Peak> peaks;
    double lastWindowPpq = 0.0;
    int    envelopeCountdown = 0;

    bool   painting   = false;
    double paintStart = 0.0, paintEnd = 0.0;
    double hoverPpq   = -1.0;

    double beatsPerBar = 4.0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PaintCanvas)
};

} // namespace pastel
