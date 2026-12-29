#pragma once
#include "Theme.h"
#include "RegionRenderer.h"
#include "../PluginProcessor.h"

namespace pastel
{

/** The display, and the only place in the plugin where you work.

    It shows the captured take. Drag across it and that stretch becomes a
    region running the selected effect; drag a selected region's end to
    move its edge; right-click or alt-click to remove it. */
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
    void mouseExit (const juce::MouseEvent&) override;

    std::function<void()> onSelectionChanged;

private:
    void timerCallback() override;
    void refreshEnvelope();
    void paintRuler (juce::Graphics&, juce::Rectangle<float>);

    float  ppqToX (double ppq) const;
    double xToPpq (float x) const;
    double snap (double ppq) const;
    juce::Rectangle<float> canvasArea() const;

    enum Drag { none, painting, resizingStart, resizingEnd };

    PastelProcessor& processor;

    std::vector<RegionRenderer::Peak> peaks;
    double lastWindowPpq = 0.0;
    int    envelopeCountdown = 0;

    Drag   drag = none;
    double paintStart = 0.0, paintEnd = 0.0;
    int    dragRegion = -1;
    double hoverPpq   = -1.0;

    double beatsPerBar = 4.0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (PaintCanvas)
};

} // namespace pastel
